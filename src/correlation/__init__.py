"""SENTRA Phase 5 Correlation Engine:
Temporal and attribute graph modeling with NetworkX.
Connects related security alerts across sliding windows (1, 5, 15, 30, 60 min)
into high-level multi-stage incidents while ignoring broadcast/gateway noise.
"""
