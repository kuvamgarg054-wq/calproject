import streamlit as st
import math

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Scientific Calculator", page_icon="🔬", layout="centered")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Exo+2:wght@300;600;800&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Exo 2', sans-serif;
    background-color: #0d0f14;
    color: #e0e6f0;
}
.stApp { background: #0d0f14; }

/* ── Title ── */
h1 {
    font-family: 'Exo 2', sans-serif !important;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
    background: linear-gradient(135deg, #00e5ff 0%, #7b61ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 0 !important;
}

/* ── Display ── */
.calc-display {
    background: #12151d;
    border: 1px solid #2a2f3d;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 16px;
    box-shadow: inset 0 2px 12px rgba(0,0,0,0.6), 0 0 30px rgba(0,229,255,0.04);
}
.display-expr {
    font-family: 'Share Tech Mono', monospace;
    font-size: 13px;
    color: #4a5578;
    min-height: 20px;
    letter-spacing: 1px;
    overflow-x: auto;
    white-space: nowrap;
}
.display-result {
    font-family: 'Share Tech Mono', monospace;
    font-size: 36px;
    font-weight: 400;
    color: #00e5ff;
    text-align: right;
    letter-spacing: 2px;
    text-shadow: 0 0 18px rgba(0,229,255,0.35);
    overflow-x: auto;
    white-space: nowrap;
    min-height: 48px;
}
.display-result.error { color: #ff4f7a; text-shadow: 0 0 18px rgba(255,79,122,0.3); font-size: 18px; }

/* ── Buttons ── */
div.stButton > button {
    width: 100%;
    height: 52px;
    border-radius: 10px;
    font-family: 'Exo 2', sans-serif;
    font-size: 15px;
    font-weight: 600;
    border: 1px solid #222636;
    cursor: pointer;
    transition: all 0.12s ease;
    letter-spacing: 0.5px;
}
div.stButton > button:hover {
    transform: translateY(-2px);
    filter: brightness(1.25);
}
div.stButton > button:active {
    transform: translateY(0);
}

/* Number buttons */
.num-btn div.stButton > button {
    background: #1a1e2e;
    color: #d4daf0;
    border-color: #2a2f45;
}

/* Operator buttons */
.op-btn div.stButton > button {
    background: #1b1f36;
    color: #7b9cff;
    border-color: #2d3460;
}

/* Scientific buttons */
.sci-btn div.stButton > button {
    background: #131825;
    color: #a78bfa;
    font-size: 13px;
    border-color: #252040;
}

/* Equals */
.eq-btn div.stButton > button {
    background: linear-gradient(135deg, #00c8e8, #7b61ff);
    color: #fff;
    border: none;
    font-size: 22px;
    box-shadow: 0 0 18px rgba(0,200,232,0.25);
}

/* Clear / special */
.clr-btn div.stButton > button {
    background: #2a1525;
    color: #ff4f7a;
    border-color: #3d1a28;
}
.spec-btn div.stButton > button {
    background: #1a2020;
    color: #00e5c0;
    border-color: #1e3030;
    font-size: 13px;
}

/* History box */
.history-box {
    background: #10131c;
    border: 1px solid #1e2235;
    border-radius: 10px;
    padding: 14px 16px;
    margin-top: 10px;
    max-height: 200px;
    overflow-y: auto;
}
.history-item {
    font-family: 'Share Tech Mono', monospace;
    font-size: 12px;
    color: #4a5578;
    border-bottom: 1px solid #1a1d28;
    padding: 5px 0;
}
.history-item span { color: #7b9cff; }
.section-label {
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #3a4060;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Session State Init ─────────────────────────────────────────────────────
def init_state():
    defaults = {
        "expr": "",          # current expression string
        "result": "0",       # display value
        "history": [],       # list of (expr, result) tuples
        "just_evaluated": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Calculator Logic ───────────────────────────────────────────────────────
def safe_eval(expr: str):
    """Safely evaluate a math expression."""
    allowed = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "asin": math.asin, "acos": math.acos, "atan": math.atan,
        "log": math.log10, "ln": math.log, "sqrt": math.sqrt,
        "abs": abs, "pi": math.pi, "e": math.e,
        "ceil": math.ceil, "floor": math.floor,
        "factorial": math.factorial, "exp": math.exp,
    }
    try:
        result = eval(expr, {"__builtins__": {}}, allowed)
        return result
    except ZeroDivisionError:
        return "Error: Divide by zero"
    except ValueError as err:
        return f"Error: {err}"
    except Exception:
        return "Error: Invalid expression"

def push(val: str):
    """Append a value to the expression."""
    if st.session_state.just_evaluated:
        # Start fresh unless it's an operator
        if val in ("+", "-", "*", "/", "**"):
            st.session_state.expr = str(st.session_state.result) + val
        else:
            st.session_state.expr = val
        st.session_state.just_evaluated = False
    else:
        st.session_state.expr += val

def evaluate():
    expr = st.session_state.expr
    if not expr:
        return
    # Replace display tokens with Python equivalents
    expr_py = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
    result = safe_eval(expr_py)
    if isinstance(result, float):
        # Clean up float display
        result = round(result, 10)
        result = int(result) if result == int(result) else result
    st.session_state.history.append((expr, str(result)))
    st.session_state.result = str(result)
    st.session_state.just_evaluated = True

def clear_all():
    st.session_state.expr = ""
    st.session_state.result = "0"
    st.session_state.just_evaluated = False

def backspace():
    if st.session_state.expr:
        st.session_state.expr = st.session_state.expr[:-1]

def push_sci(func_str: str):
    """Push a scientific function wrapper."""
    if st.session_state.just_evaluated:
        val = st.session_state.result
        st.session_state.expr = f"{func_str}({val})"
        st.session_state.just_evaluated = False
    else:
        st.session_state.expr += f"{func_str}("

# ── UI ─────────────────────────────────────────────────────────────────────
st.markdown("<h1>🔬 Sci Calc</h1>", unsafe_allow_html=True)
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

# Display panel
is_error = str(st.session_state.result).startswith("Error")
result_class = "display-result error" if is_error else "display-result"
st.markdown(f"""
<div class="calc-display">
  <div class="display-expr">{st.session_state.expr or "&nbsp;"}</div>
  <div class="{result_class}">{st.session_state.result}</div>
</div>
""", unsafe_allow_html=True)

# ── Row 0: Scientific row 1 ──────────────────────────────────────────────
sci_row1 = st.columns(5)
sci_fns1 = [("sin", "sin"), ("cos", "cos"), ("tan", "tan"), ("log", "log"), ("ln", "ln")]
for col, (label, fn) in zip(sci_row1, sci_fns1):
    with col:
        st.markdown('<div class="sci-btn">', unsafe_allow_html=True)
        if st.button(label, key=f"sci_{fn}"):
            push_sci(fn)
        st.markdown('</div>', unsafe_allow_html=True)

# ── Row 1: Scientific row 2 ──────────────────────────────────────────────
sci_row2 = st.columns(5)
sci_fns2 = [("√", "sqrt"), ("x²", "**2_"), ("xʸ", "**"), ("π", "pi"), ("e", "e")]
for col, (label, fn) in zip(sci_row2, sci_fns2):
    with col:
        st.markdown('<div class="sci-btn">', unsafe_allow_html=True)
        if st.button(label, key=f"sci2_{fn}"):
            if fn == "sqrt":
                push_sci("sqrt")
            elif fn == "**2_":
                push("**2")
            elif fn == "**":
                push("**")
            elif fn == "pi":
                push(str(round(math.pi, 8)))
            elif fn == "e":
                push(str(round(math.e, 8)))
        st.markdown('</div>', unsafe_allow_html=True)

# ── Row 2: Scientific row 3 ──────────────────────────────────────────────
sci_row3 = st.columns(5)
sci_fns3 = [("asin", "asin"), ("acos", "acos"), ("atan", "atan"), ("abs", "abs"), ("n!", "factorial")]
for col, (label, fn) in zip(sci_row3, sci_fns3):
    with col:
        st.markdown('<div class="sci-btn">', unsafe_allow_html=True)
        if st.button(label, key=f"sci3_{fn}"):
            push_sci(fn)
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

# ── Row 3: Clear / extra ──────────────────────────────────────────────────
r3 = st.columns(4)
with r3[0]:
    st.markdown('<div class="clr-btn">', unsafe_allow_html=True)
    if st.button("AC", key="ac"):
        clear_all()
    st.markdown('</div>', unsafe_allow_html=True)
with r3[1]:
    st.markdown('<div class="clr-btn">', unsafe_allow_html=True)
    if st.button("⌫", key="back"):
        backspace()
    st.markdown('</div>', unsafe_allow_html=True)
with r3[2]:
    st.markdown('<div class="spec-btn">', unsafe_allow_html=True)
    if st.button("( )", key="paren"):
        # Smart paren: count opens vs closes
        opens = st.session_state.expr.count("(")
        closes = st.session_state.expr.count(")")
        push("(" if opens == closes else ")")
    st.markdown('</div>', unsafe_allow_html=True)
with r3[3]:
    st.markdown('<div class="op-btn">', unsafe_allow_html=True)
    if st.button("÷", key="div"):
        push("/")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Rows 4-6: Digits + operators ─────────────────────────────────────────
digit_rows = [["7","8","9","×"], ["4","5","6","−"], ["1","2","3","+"]]
for i, row in enumerate(digit_rows):
    cols = st.columns(4)
    for col, val in zip(cols, row):
        with col:
            if val in ("×", "−", "+"):
                st.markdown('<div class="op-btn">', unsafe_allow_html=True)
                op_map = {"×": "*", "−": "-", "+": "+"}
                if st.button(val, key=f"op_{val}_{i}"):
                    push(op_map[val])
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="num-btn">', unsafe_allow_html=True)
                if st.button(val, key=f"num_{val}_{i}"):
                    push(val)
                st.markdown('</div>', unsafe_allow_html=True)

# ── Row 7: 0, ., =  ──────────────────────────────────────────────────────
r7 = st.columns([2, 1, 1])
with r7[0]:
    st.markdown('<div class="num-btn">', unsafe_allow_html=True)
    if st.button("0", key="zero", use_container_width=True):
        push("0")
    st.markdown('</div>', unsafe_allow_html=True)
with r7[1]:
    st.markdown('<div class="spec-btn">', unsafe_allow_html=True)
    if st.button(".", key="dot"):
        push(".")
    st.markdown('</div>', unsafe_allow_html=True)
with r7[2]:
    st.markdown('<div class="eq-btn">', unsafe_allow_html=True)
    if st.button("=", key="eq"):
        evaluate()
    st.markdown('</div>', unsafe_allow_html=True)

# ── History ───────────────────────────────────────────────────────────────
if st.session_state.history:
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    col_h, col_clr = st.columns([5, 1])
    with col_h:
        st.markdown('<div class="section-label">History</div>', unsafe_allow_html=True)
    with col_clr:
        st.markdown('<div class="clr-btn">', unsafe_allow_html=True)
        if st.button("Clear", key="clr_hist"):
            st.session_state.history = []
        st.markdown('</div>', unsafe_allow_html=True)

    items_html = "".join(
        f'<div class="history-item">{expr} <span>= {res}</span></div>'
        for expr, res in reversed(st.session_state.history[-15:])
    )
    st.markdown(f'<div class="history-box">{items_html}</div>', unsafe_allow_html=True)