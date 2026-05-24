
from flask import Flask, render_template, request, jsonify
import math
import re

app = Flask(__name__)

def safe_eval(expression, variables):
    allowed = {
        'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
        'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
        'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
        'exp': math.exp, 'log': math.log, 'log10': math.log10,
        'sqrt': math.sqrt, 'pi': math.pi, 'e': math.e,
        'abs': abs, 'pow': pow
    }
    allowed.update(variables)
    
    if re.search(r'__|import|eval|exec|compile|globals|locals', expression):
        raise ValueError("Invalid expression")
    
    try:
        code = compile(expression, '<string>', 'eval')
        return eval(code, {"__builtins__": {}}, allowed)
    except Exception as e:
        raise ValueError(f"Invalid expression: {str(e)}")

def forward_difference(f, x, h):
    return (f(x + h) - f(x)) / h

def backward_difference(f, x, h):
    return (f(x) - f(x - h)) / h

def central_difference(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    try:
        expression = request.form['function']
        x_value = float(request.form['x_value'])
        h_value = float(request.form['h_value'])
        true_derivative_expr = request.form.get('true_derivative', '')
        
        def f(x):
            return safe_eval(expression, {'x': x})
        
        fd = forward_difference(f, x_value, h_value)
        bd = backward_difference(f, x_value, h_value)
        cd = central_difference(f, x_value, h_value)
        
        result = {'forward': fd, 'backward': bd, 'central': cd}
        
        if true_derivative_expr and true_derivative_expr.strip():
            def f_prime(x):
                return safe_eval(true_derivative_expr, {'x': x})
            true_val = f_prime(x_value)
            result['true_derivative'] = true_val
            result['forward_error'] = abs(true_val - fd)
            result['backward_error'] = abs(true_val - bd)
            result['central_error'] = abs(true_val - cd)
            
            if true_val != 0:
                result['forward_rel_error'] = (abs(true_val - fd) / abs(true_val)) * 100
                result['backward_rel_error'] = (abs(true_val - bd) / abs(true_val)) * 100
                result['central_rel_error'] = (abs(true_val - cd) / abs(true_val)) * 100
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
