"""
Pattern Learning MCP Server
Exposes tools for pattern storage, retrieval, and security validation
"""

import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from pattern_db import PatternDatabase
from security_patterns import detect_vulnerabilities, get_security_recommendations, SECURITY_PATTERNS
import json
from typing import Any

# Initialize server
app = Server("pattern-learning")
db = PatternDatabase()

# Pre-populate database with known security patterns
def init_security_patterns():
    """Initialize database with known security patterns"""
    for pattern_name, pattern_data in SECURITY_PATTERNS.items():
        existing = db.get_patterns(
            category=pattern_data['category']
        )

        # Only add if not already exists
        if not any(p['vulnerability_type'] == pattern_data['vulnerability_type'] for p in existing):
            db.store_pattern(
                category=pattern_data['category'],
                vulnerability_type=pattern_data['vulnerability_type'],
                description=pattern_data['description'],
                fix_code=pattern_data['fix_code'],
                context={'pre_seeded': True}
            )

# Initialize patterns on startup
init_security_patterns()

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="get_security_patterns",
            description="Retrieve relevant security patterns for code generation. Returns patterns that should be applied to prevent common vulnerabilities.",
            inputSchema={
                "type": "object",
                "properties": {
                    "context": {
                        "type": "object",
                        "description": "Context about the code being generated (task_type, language, framework)",
                        "properties": {
                            "task_type": {"type": "string"},
                            "language": {"type": "string"},
                            "framework": {"type": "string"}
                        }
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional category filter (e.g., 'security', 'performance')",
                        "default": "security"
                    }
                },
                "required": ["context"]
            }
        ),
        Tool(
            name="validate_code_security",
            description="Analyze code for known security vulnerabilities and suggest fixes",
            inputSchema={
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The code to analyze for vulnerabilities"
                    }
                },
                "required": ["code"]
            }
        ),
        Tool(
            name="store_correction_pattern",
            description="Store a correction pattern when developer fixes generated code",
            inputSchema={
                "type": "object",
                "properties": {
                    "original_code": {
                        "type": "string",
                        "description": "The original vulnerable code"
                    },
                    "corrected_code": {
                        "type": "string",
                        "description": "The corrected secure code"
                    },
                    "vulnerability_type": {
                        "type": "string",
                        "description": "Type of vulnerability fixed"
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the correction"
                    }
                },
                "required": ["original_code", "corrected_code", "vulnerability_type", "description"]
            }
        ),
        Tool(
            name="get_database_stats",
            description="Get statistics about stored patterns",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""

    if name == "get_security_patterns":
        context = arguments.get("context", {})
        category = arguments.get("category", "security")

        # Get context-based recommendations
        recommendations = get_security_recommendations(context)

        # Get stored patterns
        stored_patterns = db.get_patterns(category=category, min_confidence=0.5)

        # Combine recommendations
        all_patterns = recommendations + [
            {
                'pattern_id': p['pattern_id'],
                'description': p['description'],
                'fix_code': p['fix_code'],
                'confidence': p['confidence']
            }
            for p in stored_patterns
        ]

        result = {
            'patterns': all_patterns,
            'count': len(all_patterns),
            'context': context
        }

        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    elif name == "validate_code_security":
        code = arguments.get("code", "")

        vulnerabilities = detect_vulnerabilities(code)

        result = {
            'vulnerabilities_found': len(vulnerabilities),
            'vulnerabilities': vulnerabilities,
            'severity_summary': {
                'HIGH': sum(1 for v in vulnerabilities if v['severity'] == 'HIGH'),
                'MEDIUM': sum(1 for v in vulnerabilities if v['severity'] == 'MEDIUM'),
                'LOW': sum(1 for v in vulnerabilities if v['severity'] == 'LOW')
            }
        }

        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    elif name == "store_correction_pattern":
        original = arguments.get("original_code")
        corrected = arguments.get("corrected_code")
        vuln_type = arguments.get("vulnerability_type")
        description = arguments.get("description")

        pattern_id = db.store_pattern(
            category="security",
            vulnerability_type=vuln_type,
            description=description,
            fix_code=corrected,
            context={'stored_by': 'developer'}
        )

        result = {
            'success': True,
            'pattern_id': pattern_id,
            'message': f'Pattern stored successfully with ID {pattern_id}'
        }

        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    elif name == "get_database_stats":
        stats = db.get_stats()

        return [TextContent(
            type="text",
            text=json.dumps(stats, indent=2)
        )]

    else:
        return [TextContent(
            type="text",
            text=json.dumps({"error": f"Unknown tool: {name}"})
        )]

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
