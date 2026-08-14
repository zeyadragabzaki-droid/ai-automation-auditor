import re

# ==========================================
# AI AUTOMATION AUDITOR - RULES & AI OPTIMIZATION ENGINE
# ==========================================

# ==========================================
# BASIC HELPERS
# ==========================================
def get_nodes(workflow):
    return workflow.get("nodes", [])

def get_connections(workflow):
    return workflow.get("connections", {})

def get_node_type(node):
    return str(node.get("type", "")).lower()

def get_node_name(node):
    return node.get("name", "Unnamed Node")

# ==========================================
# AI DETECTION
# ==========================================
def is_ai_node(node):
    node_type = get_node_type(node)
    node_name = get_node_name(node).lower()

    keywords = ["openai", "chatgpt", "llm", "anthropic", "gemini", "claude"]

    if any(keyword in node_type or keyword in node_name for keyword in keywords):
        return True
    
    if re.search(r'\bai\b', node_type) or re.search(r'\bai\b', node_name):
        return True

    return False

def get_ai_nodes(nodes):
    return [node for node in nodes if is_ai_node(node)]

# ==========================================
# CONNECTION HELPERS
# ==========================================
def get_connected_targets(connections, source_name):
    targets = []
    source_connections = connections.get(source_name, {})
    main_connections = source_connections.get("main", [])

    for output_group in main_connections:
        for connection in output_group:
            target = connection.get("node")
            if target:
                targets.append(target)

    return targets

# ==========================================
# AI CHAINS (CONSOLIDATION OPPORTUNITIES)
# ==========================================
def find_ai_chains(workflow, nodes):
    connections = get_connections(workflow)
    ai_names = {get_node_name(node) for node in get_ai_nodes(nodes)}
    chains = []

    for ai_name in ai_names:
        targets = get_connected_targets(connections, ai_name)
        for target in targets:
            if target in ai_names:
                chains.append({
                    "first": ai_name,
                    "second": target
                })

    return chains

# ==========================================
# ORPHAN NODES
# ==========================================
def find_orphan_nodes(workflow, nodes):
    connections = get_connections(workflow)
    connected_nodes = set()

    for source_name, source_data in connections.items():
        connected_nodes.add(source_name)
        for output_group in source_data.get("main", []):
            for connection in output_group:
                if connection.get("node"):
                    connected_nodes.add(connection.get("node"))

    return [get_node_name(node) for node in nodes if get_node_name(node) not in connected_nodes]

# ==========================================
# ERROR HANDLING
# ==========================================
def has_error_handling(nodes):
    keywords = ["error trigger", "errortrigger", "error handler", "error handling", "onerror"]
    for node in nodes:
        if any(keyword in str(node).lower() for keyword in keywords):
            return True
    return False

# ==========================================
# SECURITY HELPERS
# ==========================================
def find_security_issues(nodes):
    issues = []
    sensitive_keywords = ["api_key", "apikey", "access_token", "secret", "password", "private_key"]
    
    for node in nodes:
        node_text = str(node).lower()
        node_name = get_node_name(node)
        
        # 1. Sensitive Data Exposure
        if any(kw in node_text for kw in sensitive_keywords):
            issues.append({
                "severity": "critical",
                "category": "security",
                "title": f"Sensitive data exposure in '{node_name}'",
                "description": f"Node '{node_name}' appears to contain hardcoded secrets or tokens. Use credentials manager instead.",
                "type": "sensitive_data"
            })

        # 2. Webhook Security
        if "webhook" in get_node_type(node) or "webhook" in node_name:
            protection_kws = ["authentication", "auth", "header", "token", "basicauth"]
            if not any(kw in node_text for kw in protection_kws):
                issues.append({
                    "severity": "warning",
                    "category": "security",
                    "title": f"Unprotected Webhook: '{node_name}'",
                    "description": f"The webhook '{node_name}' does not show visible authentication. Ensure it is protected.",
                    "type": "webhook_security"
                })

    return issues

# ==========================================
# MAIN ANALYSIS ENGINE
# ==========================================
def analyze_workflow(workflow):
    issues = []
    nodes = get_nodes(workflow)
    connections = get_connections(workflow)

    if not nodes:
        issues.append({
            "severity": "critical",
            "category": "reliability",
            "title": "No workflow nodes detected",
            "description": "The uploaded JSON is empty or invalid.",
            "type": "no_nodes"
        })
        return issues

    # 1. Complexity
    if len(nodes) > 10:
        issues.append({
            "severity": "warning",
            "category": "efficiency",
            "title": f"High Complexity ({len(nodes)} nodes)",
            "description": "Large workflows are harder to maintain. Consider splitting into sub-workflows.",
            "type": "high_complexity"
        })

    # 2. AI Optimization Engine (The Core)
    ai_chains = find_ai_chains(workflow, nodes)
    for chain in ai_chains:
        issues.append({
            "severity": "critical",
            "category": "ai_optimization",
            "title": f"AI Consolidation Opportunity: {chain['first']} → {chain['second']}",
            "description": f"Node '{chain['second']}' directly receives the output of '{chain['first']}'. This is a prime optimization target.",
            "type": "ai_chain",
            "nodes": [chain['first'], chain['second']]
        })

    # 3. Repeated Tools
    node_types = [get_node_type(node) for node in nodes]
    checked = set()
    for node_type in node_types:
        if not node_type or node_type in checked:
            continue
        checked.add(node_type)
        count = node_types.count(node_type)
        if count >= 3:
            issues.append({
                "severity": "warning",
                "category": "efficiency",
                "title": f"Repeated Tool Detected: {node_type}",
                "description": f"The tool '{node_type}' is used {count} times. You might be repeating logic unnecessarily.",
                "type": "repeated_tool"
            })

    # 4. Error Handling
    if not has_error_handling(nodes):
        issues.append({
            "severity": "critical",
            "category": "reliability",
            "title": "Missing Global Error Handling",
            "description": "No explicit error-handling trigger was detected. Failures might go unnoticed.",
            "type": "no_error_handling"
        })

    # 5. Orphan Nodes
    orphan_nodes = find_orphan_nodes(workflow, nodes)
    if orphan_nodes:
        issues.append({
            "severity": "warning",
            "category": "reliability",
            "title": "Disconnected Nodes Detected",
            "description": f"These nodes have no active connections: {', '.join(orphan_nodes)}",
            "type": "orphan_nodes"
        })

    # 6. Security
    issues.extend(find_security_issues(nodes))

    return issues

# ==========================================
# SMART RECOMMENDATIONS GENERATOR
# ==========================================
def generate_recommendations(issues):
    recommendations = []
    titles = set()

    for issue in issues:
        issue_type = issue.get("type")
        rec = None

        if issue_type == "ai_chain":
            n1 = issue["nodes"][0]
            n2 = issue["nodes"][1]
            rec = {
                "priority": "critical",
                "title": f"Consolidate '{n1}' & '{n2}'",
                "recommendation": f"Combine '{n1}' and '{n2}' into a single AI prompt. Ask the model to return both outputs simultaneously using Structured JSON or Function Calling.",
                "impact": "Reduces AI calls by 50% for this sequence, lowers workflow latency, and significantly cuts token costs."
            }
            
        elif issue_type == "no_error_handling":
            rec = {
                "priority": "high",
                "title": "Implement an Error Trigger Node",
                "recommendation": "Add an 'Error Trigger' node to catch failures and send a Slack/Email alert automatically.",
                "impact": "Guarantees you are notified immediately when the workflow crashes."
            }

        elif issue_type == "sensitive_data":
            rec = {
                "priority": "critical",
                "title": "Migrate Hardcoded Secrets",
                "recommendation": "Remove visible API keys/passwords from the nodes and store them securely in the platform's credential manager.",
                "impact": "Prevents unauthorized access if the JSON workflow is shared or leaked."
            }

        elif issue_type == "webhook_security":
            rec = {
                "priority": "high",
                "title": "Enable Webhook Authentication",
                "recommendation": "Configure Basic Auth or Header Auth on your webhook nodes to prevent unauthorized requests.",
                "impact": "Protects your workflow from being triggered by malicious actors or bots."
            }

        # Add the recommendation if it's unique
        if rec and rec["title"] not in titles:
            recommendations.append(rec)
            titles.add(rec["title"])

    return recommendations