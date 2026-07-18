#!/bin/bash

# 1. Configuration
PYTHON_EXEC="python3"
HTML_FILE="game_tree_hover_strategies_claude.html"

# Check if the HTML file exists
if [ ! -f "$HTML_FILE" ]; then
    echo "❌ Error: Could not find '$HTML_FILE' in the current directory."
    exit 1
fi

# 2. Check Input
if [ -z "$1" ]; then
    echo "Usage: ./run_viz.sh <path_to_json_file>"
    echo "Example: ./run_viz.sh json_files/symmetric_1vs1_aircraft.json"
    exit 1
fi

JSON_INPUT="$1"
BASENAME=$(basename "$JSON_INPUT" .json)
GAME_FILE="game_files/${BASENAME}_output.game"
STRAT_PREFIX="strategies/${BASENAME}_output"
STRAT1="${STRAT_PREFIX}_1.csv"
STRAT2="${STRAT_PREFIX}_2.csv"

# Ensure output directories exist
mkdir -p game_files strategies

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  SUBGAME PERFECT NASH EQUILIBRIUM SOLVER                      ║"
echo "║  Using Backward Induction for Repeated Simultaneous Games     ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# 3. Execute Pipeline (JSON to .game for compatibility)
echo "🔹 [1/3] Transforming JSON to .game format..."
$PYTHON_EXEC pipeline.py "$JSON_INPUT" "$GAME_FILE"
if [ $? -ne 0 ]; then
    echo "❌ Pipeline failed"
    exit 1
fi

# 4. Run Backward Induction Solver (not CFR!)
echo ""
echo "🔹 [2/3] Solving for Subgame Perfect Nash Equilibrium..."
echo "         (Using Backward Induction with LP solver)"
echo ""
$PYTHON_EXEC backward_induction.py --game "$JSON_INPUT" --output "$STRAT_PREFIX"
if [ $? -ne 0 ]; then
    echo "❌ Backward induction solver failed"
    exit 1
fi

# 5. In-place Data Injection into HTML
echo ""
echo "🔹 [3/3] Updating visualization in $HTML_FILE..."
$PYTHON_EXEC -c "
import sys
import re
import os

html_path = '$HTML_FILE'
json_path = '$JSON_INPUT'
s1_path   = '$STRAT1'
s2_path   = '$STRAT2'

def js_esc(s):
    return s.replace('\\\\', '\\\\\\\\').replace('\`', '\\\\\`').replace('$', '\\\\$')

try:
    with open(html_path, 'r', encoding='utf-8') as f: content = f.read()
    with open(json_path, 'r', encoding='utf-8') as f: j_data = f.read()
    with open(s1_path, 'r', encoding='utf-8')   as f: s1_data = f.read()
    with open(s2_path, 'r', encoding='utf-8')   as f: s2_data = f.read()

    new_block = f'''const rawFiles = {{
    json: \`{js_esc(j_data)}\`,
    blue: \`{js_esc(s1_data)}\`,
    red: \`{js_esc(s2_data)}\`
}};
// AUTO-RENDER START
window.addEventListener(\"load\", () => {{
    if (typeof parseRender === \"function\") setTimeout(parseRender, 200);
}});
// AUTO-RENDER END'''

    pattern = r'const rawFiles\s*=\s*\{.*?\}(?:;|\/\/ AUTO-RENDER END)'
    
    if re.search(pattern, content, re.DOTALL):
        new_content = re.sub(pattern, new_block, content, flags=re.DOTALL)
    else:
        target = 'const rawFiles = { json: null, blue: null, red: null };'
        if target in content:
            new_content = content.replace(target, new_block)
        else:
            print('❌ Error: Could not find rawFiles declaration')
            sys.exit(1)

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f'   ✅ {html_path} updated with SPNE strategies')

except Exception as e:
    print(f'❌ Failed to update HTML: {e}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    exit 1
fi

# 6. Open in Browser
echo ""
echo "🚀 Opening visualization in browser..."
if command -v xdg-open &> /dev/null; then
    xdg-open "$HTML_FILE"
elif command -v open &> /dev/null; then
    open "$HTML_FILE"
else
    $PYTHON_EXEC -m webbrowser "$HTML_FILE"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  ✅ COMPLETE - Subgame Perfect Nash Equilibrium Found         ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Strategies display the SPNE at every subgame"
echo "🎯 This guarantees sequential rationality"
echo ""
