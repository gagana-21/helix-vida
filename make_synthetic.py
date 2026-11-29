"""Generate and save 30 synthetic VCU demo patients.

Run from the project root:
    python make_synthetic.py

Only records whose Patient ID starts with SYN are replaced.
"""

from src.synthetic import generate_synthetic_data
from src.storage import save_synthetic_data


def main():
    patients, checkins, consents = generate_synthetic_data()
    counts = save_synthetic_data(patients, checkins, consents)
    print(
        f"Created {counts['patients']} synthetic patients, "
        f"{counts['checkins']} check-ins, and "
        f"{counts['consents']} consent records."
    )


if __name__ == "__main__":
    main()
