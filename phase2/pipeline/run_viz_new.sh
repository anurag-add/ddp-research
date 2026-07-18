#!/bin/bash

# 1. Configuration
# We assume the environment is already activated as requested.
PYTHON_EXEC="python" 
HTML_FILE="game_tree_hover_strategies_claude.html"

# Check if the HTML file exists
if [ ! -f "$HTML_FILE" ]; then
    echo "❌ Error: Could not find '$HTML_FILE' in the current directory."
    exit 1
fi

# 2. Check Input
if [ -z "$1" ]; then
    echo "Usage: ./run_viz.sh <path_to_json_file>"
    echo "Example: ./run_viz.sh json_files/player_2planes_1plane.json"
    exit 1
fi

JSON_INPUT="$1"
BASENAME=$(basename "$JSON_INPUT" .json)
GAME_FILE="game_files/${BASENAME}_output.game"
STRAT1="strategies/${BASENAME}_output_1.csv"
STRAT2="strategies/${BASENAME}_output_2.csv"

# Ensure output directories exist
mkdir -p game_files strategies

# 3. Execute Pipeline and CFR
echo "🔹 [1/3] Transforming JSON to .game..."
$PYTHON_EXEC pipeline.py "$JSON_INPUT" "$GAME_FILE"

echo "🔹 [2/3] Running CFR algorithm..."
$PYTHON_EXEC utils/CFR.py --game_type file --game "$GAME_FILE"

# 4. In-place Data Injection into the New HTML
echo "🔹 [3/3] Updating data in $HTML_FILE..."
$PYTHON_EXEC -c "
import sys
import re
import os

html_path = '$HTML_FILE'
json_path = '$JSON_INPUT'
s1_path   = '$STRAT1'
s2_path   = '$STRAT2'

def js_esc(s):
    # Escape backticks, backslashes, and dollar signs for JS template literals
    return s.replace('\\\\', '\\\\\\\\').replace('\`', '\\\\\`').replace('$', '\\\\$')

try:
    # Read all files
    with open(html_path, 'r', encoding='utf-8') as f: content = f.read()
    with open(json_path, 'r', encoding='utf-8') as f: j_data = f.read()
    with open(s1_path, 'r', encoding='utf-8')   as f: s1_data = f.read()
    with open(s2_path, 'r', encoding='utf-8')   as f: s2_data = f.read()

    # Create the new data block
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

    # Regex to find 'const rawFiles = ...' 
    # This handles both the original file and any previously injected versions
    pattern = r'const rawFiles\s*=\s*\{.*?\}(?:;|\/\/ AUTO-RENDER END)'
    
    if re.search(pattern, content, re.DOTALL):
        new_content = re.sub(pattern, new_block, content, flags=re.DOTALL)
    else:
        # Fallback if regex fails (e.g. slight formatting differences)
        target = 'const rawFiles = { json: null, blue: null, red: null };'
        if target in content:
            new_content = content.replace(target, new_block)
        else:
            print('❌ Error: Could not find the rawFiles declaration in the HTML.')
            sys.exit(1)

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f'   ✅ {html_path} updated with simulation results.')

except Exception as e:
    print(f'❌ Failed to update HTML: {e}')
    sys.exit(1)
"

# 5. Open in Browser
echo "🚀 Opening $HTML_FILE..."
if command -v xdg-open &> /dev/null; then
    xdg-open "$HTML_FILE"
elif command -v open &> /dev/null; then
    open "$HTML_FILE"
else
    $PYTHON_EXEC -m webbrowser "$HTML_FILE"
fi

echo "Done."
