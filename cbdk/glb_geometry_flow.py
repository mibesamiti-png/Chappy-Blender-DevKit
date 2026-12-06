"""Conservative AST-only property-to-geometry *syntactic* evidence.

Only straight-line statements and bounded, agreeing if/else local assignments
inside explicitly selected class methods are considered, plus a single bounded
same-class helper call with explicit positional arguments. Unambiguous method-prefix
imports of bpy/bmesh are also recognized for direct method paths. A direct self.property
expression or a local alias can reach a small allowlist of Blender geometry APIs. This NEVER proves runtime behavior,
actual receiver identity, registration, a valid mesh, or a causal effect.
No addon source is imported, executed, modified or copied into the report.
"""
from __future__ import annotations

import ast
from pathlib import Path

from .glb_property_usage import _source_ast
from .glb_property_map import _scope_bindings

MAX_EVENTS_PER_FILE = 4096
MAX_EXAMPLES = 12
MAX_BRANCH_STATEMENTS = 8
MAX_BRANCH_EXPRESSION_NODES = 128
MAX_HELPER_METHODS = 64
MAX_HELPER_PARAMETERS = 8
MAX_HELPER_STATEMENTS = 8
HELPER = "same_class_helper_argument"
DIRECT = "direct_self_attribute"
STRAIGHT = "straight_line_local_alias"
BRANCH = "consistent_branch_local_alias"
PRIMITIVES = frozenset({
    "primitive_cube_add", "primitive_uv_sphere_add", "primitive_ico_sphere_add",
    "primitive_cylinder_add", "primitive_cone_add", "primitive_torus_add",
    "primitive_plane_add", "primitive_circle_add", "primitive_grid_add",
})
BMESH_OPERATIONS = frozenset({
    "create_cube", "create_uvsphere", "create_icosphere", "create_cone",
    "create_circle", "create_grid", "bevel", "subdivide_edges",
    "extrude_face_region", "extrude_edge_only", "inset_individual",
    "bisect_plane", "delete", "translate", "scale", "rotate",
})
TRANSFORM_FIELDS = frozenset({"dimensions", "scale", "location"})
# These are common modifier attributes but any Python object can define them.
# Report only a candidate assignment to such an attribute, never an
# authenticated Blender modifier or a proven effect. This allows reviewers to
# inspect bevel/solidify/boolean code without executing private addons.
MODIFIER_FIELDS = frozenset({
    "width", "segments", "profile", "thickness", "offset", "levels",
    "render_levels", "operation", "solver", "object", "use_self",
    "use_even_offset", "use_clamp_overlap",
})


def _chain(expr: ast.AST) -> tuple[str, ...]:
    names = []
    while isinstance(expr, ast.Attribute):
        names.append(expr.attr)
        expr = expr.value
    if not isinstance(expr, ast.Name):
        return ()
    names.append(expr.id)
    return tuple(reversed(names))


def _imports(tree: ast.Module) -> dict[str, str]:
    aliases = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for item in node.names:
                if item.name in {"bpy", "bmesh"}:
                    aliases[item.asname or item.name] = item.name
    bindings = _scope_bindings(tree.body)
    # A second binding makes the imported root ambiguous, even if its
    # assignment is conditional or appears after a method definition.
    return {name: module for name, module in aliases.items()
            if bindings[name] == 1}


def _method_prefix_imports(node, parameters, bindings) -> dict[str, str]:
    """Recognize explicit, uniquely bound imports before method work begins.

    A leading docstring and contiguous import statements are permitted.
    Conditional, late, wildcard and conflicting bindings are not inferred.
    Extra conservative checks cover exception and pattern bindings (which
    store names as strings), global/nonlocal declarations and explicit
    writes/deletes on the recognized module root. This is still AST evidence,
    not a proof of import identity or runtime behavior.
    """
    body = node.body
    start = int(bool(body and isinstance(body[0], ast.Expr)
                     and isinstance(body[0].value, ast.Constant)
                     and isinstance(body[0].value.value, str)))
    candidates = {}
    for statement in body[start:]:
        if not isinstance(statement, (ast.Import, ast.ImportFrom)):
            break
        if isinstance(statement, ast.Import):
            for item in statement.names:
                if item.name in {"bpy", "bmesh"}:
                    name = item.asname or item.name
                    if name not in parameters and bindings[name] == 1:
                        candidates[name] = item.name
    if not candidates:
        return {}
    for item in ast.walk(node):
        if isinstance(item, (ast.Global, ast.Nonlocal)):
            for name in item.names:
                candidates.pop(name, None)
        elif isinstance(item, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            candidates.pop(item.name, None)
        elif isinstance(item, ast.MatchMapping):
            candidates.pop(item.rest, None)
        elif isinstance(item, ast.ImportFrom) and any(a.name == "*" for a in item.names):
            return {}
        elif isinstance(item, ast.Attribute) and isinstance(item.ctx, (ast.Store, ast.Del)):
            chain = _chain(item)
            if chain:
                candidates.pop(chain[0], None)
    return candidates


def _operation(expr: ast.Call, imports: dict[str, str]) -> tuple[str, str] | None:
    names = _chain(expr.func)
    if len(names) < 3:
        return None
    root = imports.get(names[0])
    if root == "bpy" and len(names) == 4 and names[1:3] == ("ops", "mesh"):
        if names[-1] in PRIMITIVES:
            return "mesh_primitive", "bpy.ops.mesh." + names[-1]
    if root == "bmesh" and len(names) == 3 and names[1] == "ops":
        if names[-1] in BMESH_OPERATIONS:
            return "bmesh_geometry_operation", "bmesh.ops." + names[-1]
    return None


def _prefer_mode(previous: str | None, current: str) -> str:
    # Prefer an independently visible direct or straight-line path when both
    # kinds are present. Branch provenance is never silently upgraded.
    ranks = {DIRECT: 2, STRAIGHT: 1, BRANCH: 0}
    return current if previous is None or ranks[current] > ranks[previous] else previous


def _dependencies(expr: ast.AST, declared: set[str],
                  locals_: dict[str, dict[str, str]]) -> dict[str, str]:
    """Return syntactic contributing properties and strongest observed form."""
    found: dict[str, str] = {}
    stack = [expr]
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.Lambda, ast.ListComp, ast.SetComp,
                             ast.DictComp, ast.GeneratorExp)):
            continue
        stack.extend(ast.iter_child_nodes(node))
        if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load)
                and isinstance(node.value, ast.Name)
                and node.value.id == "self" and node.attr in declared):
            found[node.attr] = DIRECT
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            for prop, mode in locals_.get(node.id, {}).items():
                found[prop] = _prefer_mode(found.get(prop), mode)
    return found


def _alias_modes(deps: dict[str, str]) -> dict[str, str]:
    return {prop: STRAIGHT if mode == DIRECT else mode
            for prop, mode in deps.items()}


def _branch_expression(expr: ast.AST, declared: set[str]) -> bool:
    """Bounded arithmetic syntax only; no calls, indexing or nested scopes."""
    stack = [expr]
    count = 0
    while stack:
        node = stack.pop()
        count += 1
        if count > MAX_BRANCH_EXPRESSION_NODES:
            return False
        if isinstance(node, ast.Name):
            if node.id == "self":
                return False
        elif isinstance(node, ast.Constant):
            if type(node.value) not in (int, float, bool):
                return False
        elif isinstance(node, ast.Attribute):
            if not (isinstance(node.value, ast.Name) and node.value.id == "self"
                    and node.attr in declared):
                return False
        elif isinstance(node, ast.BinOp) and isinstance(
                node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
            stack.extend((node.left, node.right))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            stack.append(node.operand)
        else:
            return False
    return True


def _agreeing_branch_aliases(statement: ast.If, declared: set[str],
                             incoming: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    """Join only names explicitly assigned in both bounded simple arms.

    The predicate is not evaluated. A match is syntactic common dependency
    evidence, not equal values, path feasibility or a runtime effect.
    Any unsupported statement invalidates the entire branch join.
    """
    test = statement.test
    if not (isinstance(test, ast.Name)
            or (isinstance(test, ast.Constant) and type(test.value) is bool)
            or (isinstance(test, ast.Attribute)
                and isinstance(test.value, ast.Name) and test.value.id == "self")):
        return {}
    if not (1 <= len(statement.body) <= MAX_BRANCH_STATEMENTS
            and 1 <= len(statement.orelse) <= MAX_BRANCH_STATEMENTS):
        return {}

    def arm(statements):
        values = dict(incoming)
        assigned = set()
        for item in statements:
            if (not isinstance(item, ast.Assign) or len(item.targets) != 1
                    or not isinstance(item.targets[0], ast.Name)
                    or item.targets[0].id == "self"
                    or not _branch_expression(item.value, declared)):
                return None
            name = item.targets[0].id
            values[name] = _alias_modes(_dependencies(item.value, declared, values))
            assigned.add(name)
        return {name: values[name] for name in assigned}

    left, right = arm(statement.body), arm(statement.orelse)
    if left is None or right is None:
        return {}
    # Disagreeing or one-sided dependencies are not promoted. Untouched
    # incoming aliases are conservatively dropped, like unsupported branches.
    return {name: {prop: BRANCH for prop in left[name]}
            for name in left.keys() & right.keys()
            if left[name] and left[name].keys() == right[name].keys()}


def _helper_summaries(cls: ast.ClassDef, imports: dict[str, str]) -> dict:
    """Summarize a bounded nonrecursive helper's parameter-to-API syntax.

    Only a unique undecorated method with local arithmetic assignments and
    one final standalone recognized call is eligible. No imports or code
    execution, return values, inheritance or dynamic binding resolution.
    """
    methods = [fn for fn in cls.body if isinstance(fn, ast.FunctionDef)]
    if len(methods) > MAX_HELPER_METHODS:
        return {}
    bindings = _scope_bindings(cls.body)
    written_attributes = {n.attr for n in ast.walk(cls)
                          if isinstance(n, ast.Attribute)
                          and isinstance(n.ctx, (ast.Store, ast.Del))}
    summaries = {}
    for fn in methods:
        args = fn.args
        positional = [*args.posonlyargs, *args.args]
        names = [a.arg for a in positional]
        if (not names or names[0] != "self" or
                not 1 <= len(names) - 1 <= MAX_HELPER_PARAMETERS or
                fn.decorator_list or args.defaults or args.kwonlyargs or
                args.vararg or args.kwarg or bindings[fn.name] != 1 or
                fn.name in written_attributes or fn.name.startswith("__") or
                not 1 <= len(fn.body) <= MAX_HELPER_STATEMENTS):
            continue
        local_bindings = _scope_bindings(fn.body)
        if local_bindings["self"]:
            continue
        visible_imports = {name: module for name, module in imports.items()
                           if name not in names and not local_bindings[name]}
        # Parameter names serve as symbolic identifiers, not declarations.
        values = {name: {name: STRAIGHT} for name in names[1:]}

        def supported(expr):
            return (_branch_expression(expr, set()) and
                    all(n.id in values for n in ast.walk(expr)
                        if isinstance(n, ast.Name)))

        valid = True
        for statement in fn.body[:-1]:
            if (not isinstance(statement, ast.Assign) or
                    len(statement.targets) != 1 or
                    not isinstance(statement.targets[0], ast.Name) or
                    not supported(statement.value)):
                valid = False
                break
            values[statement.targets[0].id] = _dependencies(
                statement.value, set(), values)
        if not valid:
            continue
        last = fn.body[-1]
        if not isinstance(last, ast.Expr) or not isinstance(last.value, ast.Call):
            continue
        call = last.value
        operation = _operation(call, visible_imports)
        if (operation is None or any(kw.arg is None for kw in call.keywords)
                or not all(supported(arg) for arg in
                           (*call.args, *(kw.value for kw in call.keywords)))):
            continue
        used = set()
        for arg in (*call.args, *(kw.value for kw in call.keywords)):
            used.update(_dependencies(arg, set(), values))
        if used:
            summaries[fn.name] = (tuple(names[1:]), frozenset(used), operation)
    return summaries


def _calls(expr: ast.AST):
    # Do not descend into lambda / comprehension whose body is a later scope.
    stack = [expr]
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.Lambda, ast.ListComp, ast.SetComp,
                             ast.DictComp, ast.GeneratorExp)):
            continue
        if isinstance(node, ast.Call):
            yield node
        stack.extend(reversed(list(ast.iter_child_nodes(node))))


def _trace_method(cls: str, node: ast.FunctionDef | ast.AsyncFunctionDef,
                  declared: set[str], source_label: str,
                  imports: dict[str, str], helpers: dict) -> tuple[list[dict], int]:
    # Reuse the declaration inventory's syntactic binding check. Method
    # arguments and local bindings can shadow the module import for the
    # entire method; never identify a shadowed root as a Blender API.
    args = node.args
    positional = [*args.posonlyargs, *args.args]
    parameters = {a.arg for a in [*positional, *args.kwonlyargs]}
    parameters.update(a.arg for a in (args.vararg, args.kwarg) if a)
    bindings = _scope_bindings(node.body)
    if not positional or positional[0].arg != "self" or bindings["self"]:
        return [], 1
    imports = {name: module for name, module in imports.items()
               if name not in parameters and not bindings[name]}
    imports.update(_method_prefix_imports(node, parameters, bindings))
    locals_: dict[str, dict[str, str]] = {}
    hits: list[dict] = []
    skipped = 0

    def add(prop: str, category: str, api: str, line: int, mode: str):
        hits.append({
            "property": prop, "source_label": source_label,
            "class_name": cls[:128] if len(cls) <= 128 else "identifier_omitted",
            "function_name": node.name[:128] if len(node.name) <= 128 else "identifier_omitted",
            "line": line, "geometry_operation_category": category,
            "recognized_api": api, "syntactic_path": mode,
            "receiver_binding_verified": False,
            "geometry_effect_verified": False,
        })
        if len(hits) > MAX_EVENTS_PER_FILE:
            raise ValueError("Too many possible geometry flow events")

    for statement in node.body:
        # Only the explicitly bounded agreeing local-assignment join is
        # supported. No branch-local geometry calls or control dependence.
        if isinstance(statement, ast.If):
            locals_ = _agreeing_branch_aliases(statement, declared, locals_)
            skipped += 1
            continue
        # No interprocedural, loop or exception dataflow is claimed.
        if isinstance(statement, (ast.For, ast.AsyncFor, ast.While,
                                  ast.Try, ast.With, ast.AsyncWith, ast.Match,
                                  ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            skipped += 1
            locals_.clear()  # Values may be overwritten along unobserved paths.
            continue
        expression = None
        if isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            expression = statement.value
        elif isinstance(statement, (ast.Expr, ast.Return)):
            expression = statement.value
        if expression is None:
            # Import aliases, nested delete targets, and any other unsupported
            # direct statement bindings cannot preserve earlier local values.
            for name in _scope_bindings([statement]):
                locals_.pop(name, None)
            continue

        # Assignment expressions may change values within an expression
        # before later arguments are evaluated. Do not simulate their order.
        if any(isinstance(n, ast.NamedExpr) for n in ast.walk(expression)):
            locals_.clear()
            skipped += 1
            continue

        # One explicit standalone same-class call. Never infer a returned
        # value, recurse, or assume a method on another receiver is ours.
        if (isinstance(node, ast.FunctionDef) and not node.decorator_list
                and isinstance(statement, ast.Expr)
                and isinstance(expression, ast.Call)
                and isinstance(expression.func, ast.Attribute)
                and isinstance(expression.func.value, ast.Name)
                and expression.func.value.id == "self"
                and expression.func.attr in helpers):
            parameters_, used, operation = helpers[expression.func.attr]
            if (not expression.keywords and len(expression.args) == len(parameters_)
                    and all(_branch_expression(arg, declared) for arg in expression.args)):
                properties = set()
                for name, arg in zip(parameters_, expression.args):
                    if name in used:
                        properties.update(_dependencies(arg, declared, locals_))
                for prop in sorted(properties):
                    # Line/function identify the caller; recognized_api is
                    # the single summarized helper sink. Runtime binding is
                    # explicitly unverified, as for all other path modes.
                    add(prop, *operation, expression.lineno, HELPER)

        # Find recognized Blender geometry API calls and trace only properties
        # actually present in their argument expressions, not same-function
        # co-occurrence alone.
        for call in _calls(expression):
            operation = _operation(call, imports)
            if operation is None:
                continue
            deps = {}
            for arg in (*call.args, *(kw.value for kw in call.keywords)):
                for key, mode in _dependencies(arg, declared, locals_).items():
                    deps[key] = _prefer_mode(deps.get(key), mode)
            for prop, mode in sorted(deps.items()):
                add(prop, *operation, call.lineno, mode)

        # Explicit object transforms are a potential geometry path only when
        # their assigned expression is itself property-dependent.
        if isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = statement.targets if isinstance(statement, ast.Assign) else [statement.target]
            deps = _dependencies(expression, declared, locals_)
            for target in targets:
                if not isinstance(target, ast.Attribute):
                    continue
                if target.attr in TRANSFORM_FIELDS:
                    category, api = "object_transform_assignment", "object." + target.attr
                elif target.attr in MODIFIER_FIELDS:
                    category, api = "possible_modifier_setting_assignment", "modifier." + target.attr
                else:
                    continue
                for prop, mode in sorted(deps.items()):
                    add(prop, category, api, statement.lineno, mode)

            # Invalidate old aliases on reassignment; only simple local names
            # are tracked, never attributes, indexing, destructuring or scopes.
            # Unsupported tuple/list/starred assignment may overwrite an
            # earlier simple alias. Invalidate such names, never infer their
            # new values. Mixed chained targets are conservatively omitted.
            if any(not isinstance(target, (ast.Name, ast.Attribute, ast.Subscript))
                   for target in targets):
                for target in targets:
                    for name in _scope_bindings([target]):
                        locals_.pop(name, None)
                continue
            for target in targets:
                if not isinstance(target, ast.Name):
                    continue
                aliases = _alias_modes(deps)
                if isinstance(statement, ast.AugAssign):
                    for prop, mode in locals_.get(target.id, {}).items():
                        aliases[prop] = _prefer_mode(aliases.get(prop), mode)
                if aliases:
                    locals_[target.id] = aliases
                else:
                    locals_.pop(target.id, None)
    return hits, skipped


def trace_geometry_paths(sources: list[str | Path],
                         declared_by_scope: dict[tuple[str, str], set[str]]) -> dict[str, dict]:
    """Return bounded AST evidence keyed by property; no runtime claims."""
    merged: dict[str, list[dict]] = {}
    skipped = 0
    for index, source in enumerate(sources, 1):
        tree = _source_ast(source)
        imports = _imports(tree)
        module_bindings = _scope_bindings(tree.body)
        label = f"source_{index}.py"
        file_hits = 0
        for cls in tree.body:
            if not isinstance(cls, ast.ClassDef):
                continue
            props = declared_by_scope.get((label, cls.name), set())
            if not props:
                continue
            helpers = (_helper_summaries(cls, imports)
                       if module_bindings[cls.name] == 1 else {})
            for fn in cls.body:
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                hits, ignored = _trace_method(cls.name, fn, props, label, imports, helpers)
                skipped += ignored
                file_hits += len(hits)
                if file_hits > MAX_EVENTS_PER_FILE:
                    raise ValueError("Too many geometry flow events in source")
                for item in hits:
                    merged.setdefault(item["property"], []).append(item)
    result = {}
    for prop in sorted({p for group in declared_by_scope.values() for p in group}):
        items = sorted(merged.get(prop, []),
                       key=lambda x: (x["source_label"], x["class_name"],
                                      x["line"], x["geometry_operation_category"],
                                      x["recognized_api"]))
        categories = {}
        for row in items:
            name = row["geometry_operation_category"]
            categories[name] = categories.get(name, 0) + 1
        result[prop] = {
            "possible_path_count": len(items),
            "operation_counts": dict(sorted(categories.items())),
            "examples": items[:MAX_EXAMPLES],
            "examples_truncated": len(items) > MAX_EXAMPLES,
            "limited_to_straight_line_method_statements": not any(
                row["syntactic_path"] in (BRANCH, HELPER) for row in items),
            "receiver_binding_verified": False,
            "geometry_effect_verified": False,
        }
    return result
