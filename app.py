from flask import Flask, render_template, request
import re

app = Flask(__name__)

def analyze_code(code):
    lines = code.split('\n')
    total_lines = len(lines)
    blank_lines = sum(1 for l in lines if not l.strip())
    comment_lines = sum(1 for l in lines if l.strip().startswith('#'))

    # --- Try compiling code to check for syntax errors ---
    syntax_error = None
    try:
        compile(code, "<string>", "exec")
    except SyntaxError as e:
        syntax_error = f"❌ Syntax Error on line {e.lineno}: {e.msg}"

    # --- Variable naming check ---
    variables = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*=', code)
    bad_vars = [v for v in variables if not re.match(r'^[a-z_][a-z0-9_]*$', v)]

    # --- Function naming check ---
    functions = re.findall(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)', code)
    bad_funcs = [f for f in functions if not re.match(r'^[a-z_][a-z0-9_]*$', f)]

    # --- Class naming check ---
    classes = re.findall(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
    bad_classes = [c for c in classes if not re.match(r'^[A-Z][a-zA-Z0-9]*$', c)]

    # --- Indentation check ---
    bad_indent = 0
    for line in lines:
        if line.startswith(' '):
            spaces = len(line) - len(line.lstrip(' '))
            if spaces % 4 != 0:
                bad_indent += 1

    # --- Long lines check ---
    long_lines = [l for l in lines if len(l) > 100]

    # --- Extra spaces ---
    bad_spacing = sum(1 for l in lines if '  ' in l and not l.strip().startswith('#'))

    # --- Missing docstring ---
    docstring_count = len(re.findall(r'"""(.*?)"""', code, re.DOTALL))
    missing_docstring_funcs = max(0, len(functions) - docstring_count)

    # --- Comment ratio ---
    comment_ratio = (comment_lines / total_lines) * 100 if total_lines > 0 else 0

    # --- Deep nesting ---
    deep_nesting = code.count('    ') // 15

    # --- Score calculation ---
    score = 100
    if syntax_error:
        score = 0  # If syntax error, readability irrelevant
    else:
        score -= len(bad_vars) * 2
        score -= len(bad_funcs) * 2
        score -= len(bad_classes) * 2
        score -= bad_indent * 1.5
        score -= len(long_lines) * 1
        score -= bad_spacing * 1
        score -= missing_docstring_funcs * 2
        score -= deep_nesting
        score += comment_ratio * 0.3
        score = max(0, min(100, round(score, 2)))

    # --- Suggestions ---
    suggestions = []

    if syntax_error:
        suggestions.append(f"<span style='color:red;'>{syntax_error}</span>")
    if bad_vars:
        suggestions.append(f"⚠️ {len(bad_vars)} variable(s) not following snake_case naming.")
    if bad_funcs:
        suggestions.append(f"⚠️ {len(bad_funcs)} function(s) not in snake_case.")
    if bad_classes:
        suggestions.append(f"⚠️ {len(bad_classes)} class(es) not in PascalCase.")
    if bad_indent:
        suggestions.append(f"⚠️ {bad_indent} line(s) have inconsistent indentation.")
    if long_lines:
        suggestions.append(f"⚠️ {len(long_lines)} line(s) are too long (>100 characters).")
    if bad_spacing:
        suggestions.append(f"⚠️ {bad_spacing} line(s) have spacing issues.")
    if missing_docstring_funcs > 0:
        suggestions.append(f"⚠️ {missing_docstring_funcs} function(s) missing docstrings.")
    if comment_ratio < 10:
        suggestions.append("💡 Add more comments to improve understanding.")
    if deep_nesting > 0:
        suggestions.append("💡 Avoid deep nesting (too many indents).")
    if blank_lines < total_lines * 0.05:
        suggestions.append("💡 Add blank lines to separate logic blocks.")
    if not suggestions:
        suggestions.append("✅ Excellent readability and clean code!")

    return score, suggestions


@app.route('/', methods=['GET', 'POST'])
def index():
    readability_score = None
    suggestions = []
    code = ""

    if request.method == 'POST':
        code = request.form['code']
        if code.strip():
            readability_score, suggestions = analyze_code(code)
        else:
            suggestions = ["❌ No code entered. Please paste your Python code to analyze."]
            readability_score = 0

    return render_template('index.html', score=readability_score, suggestions=suggestions, code=code)


if __name__ == '__main__':
    app.run(debug=True)
