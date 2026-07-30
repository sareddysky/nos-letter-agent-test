"""
Deterministic synthetic-data seeder.

Standing in for FDOC Box (evidence documents), UCM (case + complaint
records), and PECOS (provider enrollment) since a portfolio project can't
get real access to those systems. Seeded with a fixed RNG (42) -- same
pattern as SyntheticDataSeeder in the Java version -- so re-running the
seeder against a fresh database always reproduces the same case numbers,
NPIs, and content, which matters once those cases are exported to S3 /
the Bedrock Knowledge Base and referenced by ID elsewhere.
"""
import random
from datetime import date, timedelta

from faker import Faker
from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.complaint import Complaint
from app.models.enums import CaseStatus, ComplaintSource, EnrollmentStatus, EvidenceType
from app.models.evidence import Evidence
from app.models.provider_enrollment import ProviderEnrollment
from app.seed.reference_data import (
    COMPLAINT_DESCRIPTIONS,
    EVIDENCE_DESCRIPTIONS,
    PROGRAMS,
    PROVIDER_TYPES,
    SCHEME_TYPES,
    SPECIALTIES,
)

SEED = 42


def _random_date(rng: random.Random, start: date, end: date) -> date:
    span = (end - start).days
    return start + timedelta(days=rng.randint(0, span))


def seed_database(db: Session, case_count: int = 100) -> int:
    """Idempotent-ish: skips seeding if cases already exist, so calling this
    on every app startup (like the Java version's app.seed.enabled) is safe."""
    existing = db.query(Case).count()
    if existing > 0:
        return 0

    rng = random.Random(SEED)
    fake = Faker()
    Faker.seed(SEED)

    today = date.today()
    case_window_start = today - timedelta(days=730)

    created = 0
    for i in range(1, case_count + 1):
        case_number = f"NOS-{today.year}-{i:05d}"
        opened = _random_date(rng, case_window_start, today - timedelta(days=30))
        npi = "".join(rng.choices("0123456789", k=10))

        status = rng.choices(
            list(CaseStatus),
            weights=[15, 30, 25, 20, 10],  # skewed toward active investigation stages
            k=1,
        )[0]

        case = Case(
            case_number=case_number,
            provider_name=fake.company() if rng.random() < 0.5 else fake.name(),
            npi=npi,
            specialty=rng.choice(SPECIALTIES),
            program=rng.choice(PROGRAMS),
            status=status,
            scheme_type=rng.choice(SCHEME_TYPES),
            summary_of_allegations=(
                f"Program integrity analysis identified {rng.choice(SCHEME_TYPES).lower()} "
                f"associated with NPI {npi}, referred for further review under BIU case "
                f"tracking. Initial referral basis: {rng.choice(COMPLAINT_DESCRIPTIONS).lower()}."
            ),
            opened_date=opened,
            biu_referral_date=_random_date(rng, opened, today) if rng.random() < 0.7 else None,
        )
        db.add(case)
        db.flush()  # assigns case.id without committing yet

        for _ in range(rng.randint(1, 4)):
            db.add(
                Complaint(
                    case_id=case.id,
                    source=rng.choice(list(ComplaintSource)),
                    complaint_date=_random_date(rng, opened, today),
                    description=rng.choice(COMPLAINT_DESCRIPTIONS),
                )
            )

        for _ in range(rng.randint(1, 5)):
            evidence_type = rng.choice(list(EvidenceType))
            db.add(
                Evidence(
                    case_id=case.id,
                    evidence_type=evidence_type,
                    description=rng.choice(EVIDENCE_DESCRIPTIONS[evidence_type.value]),
                    collected_date=_random_date(rng, opened, today),
                    box_document_id=f"box-doc-{rng.randint(10_000_000, 99_999_999)}",
                )
            )

        db.add(
            ProviderEnrollment(
                case_id=case.id,
                npi=npi,
                legal_business_name=case.provider_name,
                provider_type=rng.choice(PROVIDER_TYPES),
                medicare_id=f"M{rng.randint(1_000_000, 9_999_999)}",
                practice_address=fake.address().replace("\n", ", "),
                enrollment_status=rng.choices(
                    list(EnrollmentStatus), weights=[60, 15, 25], k=1
                )[0],
                enrollment_date=_random_date(rng, case_window_start - timedelta(days=1500), opened),
            )
        )

        created += 1

    db.commit()
    return created
