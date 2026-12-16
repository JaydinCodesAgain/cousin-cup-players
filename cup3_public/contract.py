"""Participant-visible protocol and championship constants."""
DISCIPLINES = (
    "Accounting", "Mathematics", "Physics", "Computer Science", "Data Science",
    "Economics", "Business Management", "Engineering", "Logical Reasoning",
    "Football Analytics", "Project Management", "Logistics", "Natural Language Processing",
    "Machine Learning", "Decision Theory", "General Intelligence",
)
ARENAS = {
    "gold": "Gold Rush", "turf": "Turf War", "relay": "Relay Race",
    "parcel": "Parcel Run", "power": "Power Grid", "empire": "Resource Empire",
    "maze": "Maze Runner", "supply": "Supply Chain", "survival": "Survival Grid",
    "territory": "Territory Command",
}
LEVELS = ("Foundation", "Intermediate", "Advanced", "Expert", "Grandmaster")
TIERS = ("Standard", "Advanced", "Extreme")
SIZES = (15, 25, 40, 60)
POINTS = {
    "academic": 4800, "strategy": 3000, "generalisation": 700, "adaptability": 500,
    "efficiency": 300, "reliability": 300, "calibration": 200, "verification": 200,
}
ABSTAIN = "INSUFFICIENT_INFORMATION"
LIMITS = {
    "cpu_cores": 0.5, "memory_mib": 128, "pids": 16, "reply_bytes": 8192,
    "observation_bytes": 262144, "solve_seconds": 1.5, "act_seconds": 0.75,
    "initialise_seconds": 1.5, "pilot_rounds": 1, "review_rounds": 1,
}
