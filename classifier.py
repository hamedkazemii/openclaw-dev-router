class Classifier:
    """
    Capability-based task classifier for OpenClaw Development Model Router v2.0.

    Uses weighted keyword scoring with de-duplicated matches:
      - primary keywords (strong task indicators) score 2 each
      - secondary keywords (supporting context) score 1 each
    """

    # --- Keyword sets: primary (weight 2) and secondary (weight 1) ---

    _DOCUMENTATION_PRIMARY = ["typo", "readme", "documentation", "format"]
    _DOCUMENTATION_SECONDARY = ["doc", "comment", "markdown", "changelog",
                                 "license", "contributing", "wiki", "guide"]

    _CODING_PRIMARY = ["python", "javascript", "typescript", "implement",
                        "add feature", "new function", "build"]
    _CODING_SECONDARY = ["fix", "bug", "code", "refactor", "rewrite",
                          "class", "method", "function", "module", "feature"]

    _DEBUGGING_PRIMARY = ["debug", "traceback", "stack trace", "exception",
                           "crash", "segmentation fault"]
    _DEBUGGING_SECONDARY = ["error", "fail", "broken", "not working",
                               "issue", "log", "logs", "stacktrace", "trace"]

    _ARCHITECTURE_PRIMARY = ["architecture", "design pattern", "system design"]
    _ARCHITECTURE_SECONDARY = ["structure", "layout", "component",
                                "microservice", "microservices", "monolith", "monolithic",
                                "service", "api design", "schema", "technical design",
                                "design", "system", "framework", "infrastructure"]

    _REASONING_PRIMARY = ["reasoning", "evaluate", "trade-off", "tradeoff",
                           "decision", "rationale", "justify"]
    _REASONING_SECONDARY = ["analyze", "compare", "why", "how should",
                             "explain", "assess", "trade off"]

    _SECURITY_PRIMARY = ["security", "vulnerability", "encrypt", "hash",
                          "penetration", "cve"]
    _SECURITY_SECONDARY = ["authentication", "authorization",
                            "sanitize", "sanitiz", "xss", "sql injection",
                            "csrf", "audit", "secure"]

    _RESEARCH_PRIMARY = ["research", "investigate", "explore", "survey",
                          "literature", "benchmark"]
    _RESEARCH_SECONDARY = ["state of the art", "best practice", "alternatives",
                            "options", "study"]

    # Tie-break priority: higher number wins when weighted scores are equal.
    # Reasoning outranks architecture on ties (e.g. "evaluate microservices trade-offs").
    _PRIORITY = {
        "security": 7,
        "reasoning": 6,
        "architecture": 5,
        "research": 4,
        "debugging": 3,
        "coding": 2,
        "documentation": 1,
    }

    def __init__(self):
        self._capability_map = {
            "documentation": (self._DOCUMENTATION_PRIMARY, self._DOCUMENTATION_SECONDARY),
            "coding": (self._CODING_PRIMARY, self._CODING_SECONDARY),
            "debugging": (self._DEBUGGING_PRIMARY, self._DEBUGGING_SECONDARY),
            "architecture": (self._ARCHITECTURE_PRIMARY, self._ARCHITECTURE_SECONDARY),
            "reasoning": (self._REASONING_PRIMARY, self._REASONING_SECONDARY),
            "security": (self._SECURITY_PRIMARY, self._SECURITY_SECONDARY),
            "research": (self._RESEARCH_PRIMARY, self._RESEARCH_SECONDARY),
        }

    def classify(self, request: str):
        """
        Classify a request into:
          - task_type (primary capability)
          - operation (create|modify|delete|review|query)
          - complexity (simple|medium|large|expert)
        """
        request_lower = request.lower()

        # 1. Score every capability (de-duplicated unique keyword matches)
        scores = {}
        for capability, (primary_kws, secondary_kws) in self._capability_map.items():
            primary_matches = {kw for kw in primary_kws if kw in request_lower}
            secondary_matches = {kw for kw in secondary_kws if kw in request_lower}
            score = 2 * len(primary_matches) + 1 * len(secondary_matches)
            if score > 0:
                scores[capability] = score

        if scores:
            # Highest score wins; ties broken by _PRIORITY (higher wins)
            task_type = max(
                scores,
                key=lambda k: (scores[k], self._PRIORITY.get(k, 0))
            )
        else:
            task_type = "coding"  # Default

        # 2. Determine operation
        operation = self._detect_operation(request_lower)

        # 3. Determine complexity
        complexity = self._estimate_complexity(task_type, operation, request_lower)

        return task_type, operation, complexity

    def _detect_operation(self, request_lower: str) -> str:
        if any(w in request_lower for w in ["create", "add", "new", "generate", "build"]):
            return "create"
        if any(w in request_lower for w in ["fix", "change", "update", "modify", "patch", "debug", "correct"]):
            return "modify"
        if any(w in request_lower for w in ["delete", "remove", "drop", "purge"]):
            return "delete"
        if any(w in request_lower for w in ["review", "check", "verify", "inspect", "audit", "examine"]):
            return "review"
        return "query"

    def _estimate_complexity(self, task_type: str, operation: str, request_lower: str) -> str:
        # Heuristic overrides
        if any(w in request_lower for w in ["system design", "new architecture", "autonomous ai system"]):
            return "expert"
        if any(w in request_lower for w in ["refactor", "migration", "large change", "repository wide"]):
            return "large"
        if any(w in request_lower for w in ["typo", "readme", "comment", "documentation", "format"]):
            return "simple"
        if any(w in request_lower for w in ["debug", "error", "trace", "bug", "fix"]):
            return "medium"

        mapping = {
            "documentation": "simple",
            "coding": "medium",
            "debugging": "medium",
            "architecture": "expert",
            "reasoning": "large",
            "security": "large",
            "research": "large",
        }
        return mapping.get(task_type, "medium")
