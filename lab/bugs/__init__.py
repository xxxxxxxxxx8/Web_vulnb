from . import access_control, mass_assignment, path_traversal, sql_injection, ssrf, stored_xss

ALL = {
    'sql-injection': sql_injection,
    'stored-xss': stored_xss,
    'access-control': access_control,
    'path-traversal': path_traversal,
    'ssrf': ssrf,
    'mass-assignment': mass_assignment,
}
