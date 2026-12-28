"""KhaoJai — a vision document agent for Thai paperwork.

Reads a photo of a Thai document with NVIDIA Nemotron 3.5 Super VL on
Nebius Token Factory, verifies the dates with a deterministic Thai
calendar engine, checks current rules with Tavily, and turns the result
into an action plan with calendar reminders.
"""

__version__ = "0.1.0"
