import os
import ast
import astunparse

def strip_docstrings_and_comments(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()
    
    # Simple regex to remove # comments (not foolproof but works for simple files)
    import re
    source_no_comments = re.sub(r'(?<!["\'])#.*', '', source)
    
    try:
        parsed = ast.parse(source_no_comments)
    except SyntaxError:
        return # Skip if syntax error due to regex breaking things
        
    for node in ast.walk(parsed):
        if not isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Module)):
            continue
        
        if not len(node.body):
            continue
            
        if not isinstance(node.body[0], ast.Expr):
            continue
            
        if not hasattr(node.body[0], 'value') or not isinstance(node.body[0].value, ast.Constant):
            continue
            
        if isinstance(node.body[0].value.value, str):
            node.body.pop(0)

    try:
        new_source = astunparse.unparse(parsed)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_source)
    except Exception as e:
        pass

for root, dirs, files in os.walk('backend'):
    for file in files:
        if file.endswith('.py'):
            strip_docstrings_and_comments(os.path.join(root, file))

print("Python files stripped.")
