
import os

print("\nPHASE 1 — REPLAY VALIDATION\n")
os.system("python replay_hash_validator.py")

print("\nPHASE 2 — CORRUPTION VALIDATION\n")
os.system("python corruption_test_engine.py")

print("\nPHASE 3 — RECOVERY VALIDATION\n")
os.system("python recovery_validator.py")

print("\nDETERMINISTIC VALIDATION PIPELINE COMPLETED")
