import re

static_skip_paths = {
    "",
    "/docs/swagger",
    "/static/swagger-ui-bundle.js",
    "/openapi.json",
    "/static/swagger-ui.css",
    "/docs/redoc",
    "/static/redoc.standalone.js",
    "/gpu/gpu-info",
    "/gpu/gpu-metrics",
    "/gpu/mig-metrics",
    "/nodes/arch",
    "/nodes/metrics"
}

# Original dynamic patterns
dynamic_skip_patterns = [
    "/gpu/gpu-arch/{node_name}",
    "/gpu/gpu-arch/{node_name}/{gpu_uuid}"
]

static_skip_patterns_regex = [f"^{re.escape(p)}$" for p in static_skip_paths]

# Convert dynamic patterns to regex
dynamic_skip_patterns_regex = [
    "^" + re.sub(r"{\w+}", r"[^/]+", p) + "$" for p in dynamic_skip_patterns
]
skip_patterns = static_skip_patterns_regex + dynamic_skip_patterns_regex
