"""Deterministic offline outputs for local demo mode."""

from __future__ import annotations

from app.models.schemas import AssumptionItem, AssumptionReport, ReflectionReport


def _is_support_case(request_text: str) -> bool:
    lowered = request_text.lower()
    return any(
        keyword in lowered
        for keyword in (
            "customer service",
            "knowledge base",
            "ticket triage",
            "support process",
            "support team",
            "first-response",
            "first response",
        )
    )


def build_demo_profile(request_text: str) -> dict[str, object]:
    """Return request-aware demo content for offline verification."""

    if _is_support_case(request_text):
        return {
            "problem_statement": (
                "The company currently handles support through a shared email inbox, which creates slow response times, "
                "inconsistent prioritization, and no searchable knowledge base for repeat issues."
            ),
            "objectives": [
                "Reduce first-response time by 40 percent within 8 weeks.",
                "Introduce a simple ticket triage flow for support requests.",
                "Publish a knowledge base for the most common customer questions.",
                "Create a lightweight support operating model the team can maintain.",
            ],
            "success_metrics": [
                "First-response time reduced by at least 40 percent.",
                "At least 60 percent of repeat questions deflected through the knowledge base.",
                "All support requests routed through a documented triage workflow.",
                "Support ownership and escalation paths documented and adopted.",
            ],
            "timeline": [
                {"phase": "Week 1: Discovery and current-state review", "duration": "1 week"},
                {"phase": "Week 2: Requirements and support taxonomy", "duration": "1 week"},
                {"phase": "Week 3: Knowledge base structure and triage design", "duration": "1 week"},
                {"phase": "Week 4: Draft content and workflow setup", "duration": "1 week"},
                {"phase": "Week 5: Pilot with support team", "duration": "1 week"},
                {"phase": "Week 6: Iterate and finalize", "duration": "1 week"},
                {"phase": "Week 7: Rollout and training", "duration": "1 week"},
                {"phase": "Week 8: Measurement and handoff", "duration": "1 week"},
            ],
            "budget": {
                "labor": 9000,
                "software": 2500,
                "content": 1500,
                "contingency": 1000,
                "total": 14000,
                "currency": "USD",
            },
            "risks": [
                "Incomplete support history may slow taxonomy design.",
                "Low adoption if the knowledge base is not easy to maintain.",
                "Unclear ownership between support and operations may delay rollout.",
                "Ticket categories may need tuning after the pilot phase.",
            ],
            "assumptions": [
                {"key": "Company", "value": "Acme Technologies", "rationale": "Neutral enterprise placeholder"},
                {"key": "Team Size", "value": "150 employees", "rationale": "Matches the request and keeps scope realistic"},
                {"key": "Support Volume", "value": "Moderate inbound ticket volume", "rationale": "Reasonable default for a mid-sized SaaS company"},
                {"key": "Tooling", "value": "A lightweight shared support platform", "rationale": "Fits the budget and 8-week timeline"},
                {"key": "Stakeholder Group", "value": "Support, Operations, and Product", "rationale": "Represents the cross-functional ownership model"},
            ],
            "stakeholders": [
                ("Head of Customer Support", "Business owner"),
                ("Support Lead", "Workflow owner"),
                ("Product Manager", "Knowledge base reviewer"),
                ("Operations Manager", "Implementation sponsor"),
            ],
        }

    return {
        "problem_statement": f"The request requires OrionAI to produce a business-ready document for: {request_text}",
        "objectives": [
            "Clarify the business need and delivery scope.",
            "Define a practical implementation roadmap.",
            "Quantify timeline, budget, and delivery risks.",
        ],
        "success_metrics": [
            "Document delivered in a polished business format.",
            "Core proposal sections covered.",
            "Assumptions and risks made explicit.",
        ],
        "timeline": [
            {"phase": "Discovery", "duration": "Week 1"},
            {"phase": "Design", "duration": "Week 2"},
            {"phase": "Build", "duration": "Weeks 3-5"},
            {"phase": "Validate", "duration": "Week 6"},
            {"phase": "Launch", "duration": "Week 7"},
        ],
        "budget": {
            "labor": 15000,
            "software": 2500,
            "contingency": 2000,
            "total": 19500,
            "currency": "USD",
        },
        "risks": [
            "Requirements ambiguity",
            "Stakeholder alignment delays",
            "Data quality issues",
            "Adoption resistance",
        ],
        "assumptions": [
            {"key": "Company", "value": "Acme Technologies", "rationale": "Neutral enterprise placeholder"},
            {"key": "Department", "value": "Operations", "rationale": "Common owner for process documents"},
            {"key": "Audience", "value": "Business stakeholders", "rationale": "Appropriate default audience for proposals"},
            {"key": "Version", "value": "1.0", "rationale": "Standard first release version"},
            {"key": "Purpose", "value": "Employee or process onboarding", "rationale": "Useful default business purpose"},
        ],
        "stakeholders": [
            ("Executive Sponsor", "Decision maker"),
            ("Business Owner", "Problem owner"),
            ("Operations Team", "Process users"),
            ("Delivery Lead", "Execution lead"),
        ],
    }


def build_demo_plan(request_text: str) -> list[dict[str, object]]:
    """Return a stable plan shape for offline verification."""

    if _is_support_case(request_text):
        return [
            {"step": 1, "task": "Understand support pain points", "tool": "None"},
            {"step": 2, "task": "Define support objectives", "tool": "LLM"},
            {"step": 3, "task": "Design ticket triage workflow", "tool": "Timeline Tool"},
            {"step": 4, "task": "Estimate implementation budget", "tool": "Budget Tool"},
            {"step": 5, "task": "Assess support delivery risks", "tool": "Risk Tool"},
            {"step": 6, "task": "Generate business case document", "tool": "Document Tool"},
        ]

    return [
        {"step": 1, "task": "Understand user request", "tool": "None"},
        {"step": 2, "task": "Generate project objectives", "tool": "LLM"},
        {"step": 3, "task": "Generate timeline", "tool": "Timeline Tool"},
        {"step": 4, "task": "Generate budget", "tool": "Budget Tool"},
        {"step": 5, "task": "Assess risks", "tool": "Risk Tool"},
        {"step": 6, "task": "Generate DOCX", "tool": "Document Tool"},
    ]


def build_demo_assumptions(request_text: str) -> AssumptionReport:
    """Return a realistic assumption set for missing business context."""

    profile = build_demo_profile(request_text)
    assumptions = [
        AssumptionItem.model_validate(item) for item in profile["assumptions"]
    ]
    missing = [item.key.replace("_", " ").title() for item in assumptions if item.key]
    return AssumptionReport(missing=missing, assumptions=assumptions)


def build_demo_reflection() -> ReflectionReport:
    """Return a positive reflection result for offline verification."""

    return ReflectionReport(
        score=95,
        missing=[],
        strengths=["Professional formatting", "Complete timeline", "Reasonable budget"],
        improvements=["Expand risk mitigation if more project data becomes available"],
        should_rewrite=False,
    )


def build_demo_content(request_text: str) -> str:
    """Generate a concise narrative section when no model is available."""

    profile = build_demo_profile(request_text)
    if _is_support_case(request_text):
        return (
            "This proposal recommends a focused support transformation program for a mid-sized SaaS team. "
            f"Problem statement: {profile['problem_statement']} Objectives include: "
            + " ".join(profile["objectives"])
        )

    return (
        f"This proposal addresses {request_text}. OrionAI identified a pragmatic implementation path, "
        "balanced the scope against delivery risk, and prepared an executive-ready document package."
    )


def build_demo_problem_statement(request_text: str) -> str:
    """Return a request-specific problem statement for the DOCX generator."""

    return str(build_demo_profile(request_text)["problem_statement"])


def build_demo_success_metrics(request_text: str) -> list[str]:
    """Return request-specific success metrics."""

    return [str(item) for item in build_demo_profile(request_text)["success_metrics"]]


def build_demo_timeline(request_text: str) -> list[dict[str, str]]:
    """Return request-specific timeline rows."""

    return [dict(item) for item in build_demo_profile(request_text)["timeline"]]


def build_demo_budget(request_text: str) -> dict[str, int | str]:
    """Return request-specific budget data."""

    return dict(build_demo_profile(request_text)["budget"])


def build_demo_risks(request_text: str) -> list[str]:
    """Return request-specific risk items."""

    return [str(item) for item in build_demo_profile(request_text)["risks"]]


def build_demo_stakeholders(request_text: str) -> list[tuple[str, str]]:
    """Return request-specific stakeholder rows."""

    profile = build_demo_profile(request_text)
    return [tuple(item) for item in profile["stakeholders"]]


def build_demo_objectives(request_text: str) -> list[str]:
    """Return request-specific objective bullets."""

    return [str(item) for item in build_demo_profile(request_text)["objectives"]]