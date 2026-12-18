"""Seed script: creates demo data for PharmaLead AI."""
import sys, os, json, random
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models.models import User, SalesRep, Lead, LeadScore, Assignment, Opportunity, FollowUp, Interaction, Notification, AuditLog, AIMessage
from app.ml.scoring import train_model, score_lead, MODEL_PATH

random.seed(42)

def clear_db(db):
    for model in [AIMessage, AuditLog, Notification, Interaction, FollowUp, Opportunity, Assignment, LeadScore, Lead, SalesRep, User]:
        db.query(model).delete()
    db.commit()
    print("Database cleared.")

REPS = [
    {"name": "Priya Sharma",   "email": "priya@pharmalead.ai",   "territory": "South", "cities": ["Chennai","Bangalore","Hyderabad"], "specs": ["cardiology","oncology"],   "rating": 4.5},
    {"name": "Rahul Verma",    "email": "rahul@pharmalead.ai",   "territory": "North", "cities": ["Delhi","Lucknow","Jaipur"],       "specs": ["diabetes","neurology"],    "rating": 3.8},
    {"name": "Anita Patel",    "email": "anita@pharmalead.ai",   "territory": "West",  "cities": ["Mumbai","Pune","Ahmedabad"],      "specs": ["vaccines","diagnostics"],  "rating": 4.2},
    {"name": "Suresh Nair",    "email": "suresh@pharmalead.ai",  "territory": "South", "cities": ["Kochi","Coimbatore","Mysore"],    "specs": ["general","cardiology"],    "rating": 3.5},
    {"name": "Kavita Singh",   "email": "kavita@pharmalead.ai",  "territory": "North", "cities": ["Chandigarh","Amritsar","Agra"],   "specs": ["oncology","vaccines"],     "rating": 4.0},
    {"name": "Arjun Reddy",    "email": "arjun@pharmalead.ai",   "territory": "East",  "cities": ["Kolkata","Bhubaneswar","Patna"],  "specs": ["diagnostics","diabetes"],  "rating": 3.9},
]

ORGS = [
    ("Apollo Hospitals", "hospital"), ("Fortis Healthcare", "hospital"),
    ("Manipal Hospital", "hospital"), ("AIIMS Delhi", "hospital"),
    ("Medanta", "hospital"), ("Max Healthcare", "hospital"),
    ("Sunshine Clinic", "clinic"), ("LifeCare Clinic", "clinic"),
    ("Primary Health Clinic", "clinic"), ("Family Health Clinic", "clinic"),
    ("Star Labs", "laboratory"), ("Genova Diagnostics", "laboratory"),
    ("Thyrocare", "laboratory"), ("Dr. Lal PathLabs", "laboratory"),
    ("MedX Distributors", "distributor"), ("PharmaCare Dist.", "distributor"),
    ("HealthBridge", "distributor"), ("MedLink India", "distributor"),
    ("Apollo Pharmacy", "pharmacy"), ("MedPlus", "pharmacy"),
    ("Netmeds", "pharmacy"), ("1mg Pharmacy", "pharmacy"),
    ("IIT Bombay Research", "research_institution"), ("TIFR Labs", "research_institution"),
    ("CSIR-IICB", "research_institution"), ("Biocon Research", "research_institution"),
]

CONTACTS = [
    ("Dr. Ravi Kumar", "Medical Director"), ("Dr. Sunita Rao", "HOD Cardiology"),
    ("Mr. Amit Jain", "Purchase Manager"), ("Dr. Meera Pillai", "Chief Pharmacist"),
    ("Dr. Arvind Nair", "Research Head"), ("Ms. Deepa Krishnan", "Lab Director"),
    ("Mr. Sanjay Gupta", "CEO"), ("Dr. Pooja Mehta", "Clinical Lead"),
    ("Mr. Rajan Shah", "Operations Head"), ("Dr. Lakshmi Iyer", "Medical Officer"),
]

CITIES = [
    ("Chennai", "South"), ("Bangalore", "South"), ("Hyderabad", "South"),
    ("Kochi", "South"), ("Coimbatore", "South"),
    ("Mumbai", "West"), ("Pune", "West"), ("Ahmedabad", "West"),
    ("Delhi", "North"), ("Lucknow", "North"), ("Jaipur", "North"),
    ("Kolkata", "East"), ("Bhubaneswar", "East"), ("Patna", "East"),
]

PRODUCTS = ["oncology", "cardiology", "diagnostics", "vaccines", "diabetes", "neurology", "general"]
SOURCES = ["website", "conference", "campaign", "referral", "distributor", "field_sales"]
POTENTIALS = ["high", "medium", "low"]
STAGES = ["New", "Qualified", "Proposal", "Negotiation", "Converted", "Lost"]

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    clear_db(db)

    # Train model
    if not MODEL_PATH.exists():
        print("Training ML model…")
        train_model()

    # Admin
    admin_user = User(email="admin@pharmalead.ai", name="Admin User",
                      hashed_password=hash_password("admin123"), role="admin")
    db.add(admin_user)
    db.flush()

    # Demo rep user
    demo_rep_user = User(email="rep@pharmalead.ai", name="Demo Rep",
                         hashed_password=hash_password("rep123"), role="rep")
    db.add(demo_rep_user)
    db.flush()

    # Sales reps
    rep_objects = []
    for i, r in enumerate(REPS):
        u = User(email=r["email"], name=r["name"],
                 hashed_password=hash_password("rep123"), role="rep")
        db.add(u)
        db.flush()
        rep = SalesRep(
            user_id=u.id,
            territory=r["territory"],
            cities=json.dumps(r["cities"]),
            specializations=json.dumps(r["specs"]),
            customer_segments=json.dumps(["hospital", "clinic"] if i % 2 == 0 else ["distributor", "pharmacy"]),
            capacity=random.randint(15, 25),
            current_load=0,
            availability=True,
            performance_rating=r["rating"],
            total_conversions=random.randint(5, 30),
        )
        db.add(rep)
        db.flush()
        rep_objects.append(rep)

    # Assign demo rep to first rep object for display
    demo_rep = SalesRep(
        user_id=demo_rep_user.id,
        territory="South",
        cities=json.dumps(["Chennai", "Bangalore"]),
        specializations=json.dumps(["cardiology", "oncology"]),
        customer_segments=json.dumps(["hospital", "clinic"]),
        capacity=20, current_load=0, availability=True,
        performance_rating=4.0, total_conversions=8,
    )
    db.add(demo_rep)
    db.flush()
    rep_objects.append(demo_rep)
    db.commit()

    # Leads
    lead_objects = []
    for i in range(70):
        org, org_type = random.choice(ORGS)
        contact, desig = random.choice(CONTACTS)
        city, territory = random.choice(CITIES)
        product = random.choice(PRODUCTS)
        source = random.choice(SOURCES)
        potential = random.choices(POTENTIALS, weights=[0.3, 0.45, 0.25])[0]
        value = random.choice([50000, 100000, 200000, 500000, 1000000, 2000000])
        engagement = random.randint(2, 5)
        intent = random.randint(2, 5)
        created_days_ago = random.randint(1, 120)
        created_at = datetime.utcnow() - timedelta(days=created_days_ago)

        stage_weights = [0.25, 0.20, 0.20, 0.15, 0.12, 0.08]
        stage = random.choices(STAGES, weights=stage_weights)[0]

        lead = Lead(
            org_name=f"{org} {chr(65 + (i % 26))}" if i >= len(ORGS) else org,
            org_type=org_type,
            contact_person=contact,
            designation=desig,
            email=f"{contact.lower().replace(' ', '.').replace('dr.', '').replace('mr.', '').replace('ms.', '').strip()}.{i}@{org.lower().replace(' ', '').replace('.','')[:10]}.com",
            phone=f"+91 {random.randint(70000,99999)} {random.randint(10000,99999)}",
            city=city, territory=territory,
            product_interest=product,
            business_potential=potential,
            estimated_value=float(value),
            inquiry_source=source,
            engagement_level=engagement,
            purchase_intent=intent,
            notes=f"Lead from {source}. Interested in {product} products." if random.random() > 0.4 else None,
            consent_email=random.random() > 0.1,
            consent_phone=random.random() > 0.15,
            communication_pref=random.choice(["email", "phone", "both"]),
            stage=stage,
            created_by=admin_user.id,
            is_active=True,
        )
        lead.created_at = created_at
        lead.updated_at = created_at
        db.add(lead)
        db.flush()
        lead_objects.append(lead)

        # Score
        result = score_lead(lead)
        ls = LeadScore(
            lead_id=lead.id,
            score=result["score"],
            priority=result["priority"],
            conversion_probability=result["conversion_probability"],
            factors=json.dumps(result["factors"]),
            model_version=result["model_version"],
            scored_at=created_at,
        )
        db.add(ls)

    db.commit()

    # Assign leads to reps
    for idx, lead in enumerate(lead_objects):
        rep = rep_objects[idx % len(rep_objects)]
        a = Assignment(
            lead_id=lead.id,
            sales_rep_id=rep.id,
            assigned_by=admin_user.id,
            assignment_method=random.choice(["ai_recommended", "manual"]),
            recommendation_scores=json.dumps([]),
            status="active",
            assigned_at=lead.created_at + timedelta(hours=random.randint(1, 24)),
        )
        db.add(a)
        rep.current_load = (rep.current_load or 0) + 1
        if lead.stage == "Converted":
            rep.total_conversions = (rep.total_conversions or 0) + 1

    db.commit()

    # Opportunities
    opp_stages = ["New", "Qualified", "Proposal", "Negotiation", "Converted", "Lost"]
    for lead in lead_objects[::2]:  # Every other lead has an opportunity
        days_inactive = random.randint(1, 30)
        last_act = datetime.utcnow() - timedelta(days=days_inactive)
        opp = Opportunity(
            lead_id=lead.id,
            title=f"{lead.org_name} - {lead.product_interest or 'Pharma'} Deal",
            stage=lead.stage,
            value=lead.estimated_value or 100000,
            probability=random.uniform(0.2, 0.9),
            expected_close=datetime.utcnow() + timedelta(days=random.randint(30, 180)),
            last_activity=last_act,
            is_stalled=days_inactive > 14,
            notes=f"Opportunity for {lead.product_interest} supply agreement.",
            created_at=lead.created_at,
        )
        db.add(opp)

    db.commit()

    # Follow-ups
    for lead in lead_objects[:50]:
        due = datetime.utcnow() + timedelta(days=random.randint(-5, 14))
        status = "overdue" if due < datetime.utcnow() else "pending"
        rep_assignment = db.query(Assignment).filter(Assignment.lead_id == lead.id).first()
        assigned_to = rep_objects[0].user_id if not rep_assignment else (
            db.query(SalesRep).filter(SalesRep.id == rep_assignment.sales_rep_id).first().user_id
        )
        f = FollowUp(
            lead_id=lead.id,
            assigned_to=assigned_to,
            title=random.choice(["Demo Call", "Product Discussion", "Proposal Review", "Follow-up Email", "Site Visit"]),
            description=f"Follow up with {lead.contact_person} about {lead.product_interest}",
            due_date=due,
            status=status,
            priority=random.choice(["high", "medium", "low"]),
        )
        db.add(f)

    db.commit()

    # Interactions
    for lead in lead_objects[:60]:
        for _ in range(random.randint(0, 4)):
            days_ago = random.randint(1, 90)
            interaction = Interaction(
                lead_id=lead.id,
                user_id=admin_user.id,
                interaction_type=random.choice(["call", "email", "meeting", "note", "visit"]),
                summary=random.choice([
                    "Had a productive discussion about product portfolio.",
                    "Sent product brochure and pricing details.",
                    "Scheduled a demo for next week.",
                    "Contact requested more clinical data.",
                    "Positive response — moving to proposal stage.",
                    "Follow-up call completed. Interest confirmed.",
                ]),
                outcome=random.choice(["positive", "neutral", "needs_follow_up", "not_interested"]),
                next_action=random.choice(["Send proposal", "Schedule demo", "Follow up in 1 week", "Connect with decision maker"]),
                created_at=datetime.utcnow() - timedelta(days=days_ago),
            )
            db.add(interaction)

    db.commit()

    # Notifications
    for rep in rep_objects[:6]:
        if rep.user_id:
            for lead in lead_objects[:5]:
                n = Notification(
                    user_id=rep.user_id,
                    title="New Lead Assigned",
                    message=f"You have been assigned lead: {lead.org_name}",
                    notification_type="assignment",
                    related_lead_id=lead.id,
                    is_read=random.random() > 0.5,
                )
                db.add(n)
            # Overdue follow-up notification
            db.add(Notification(
                user_id=rep.user_id,
                title="Overdue Follow-up",
                message="You have overdue follow-ups that need attention",
                notification_type="overdue",
                is_read=False,
            ))

    db.commit()

    # Audit logs
    for i, lead in enumerate(lead_objects[:10]):
        db.add(AuditLog(
            user_id=admin_user.id,
            action="create_lead",
            resource_type="lead",
            resource_id=lead.id,
            details=json.dumps({"org": lead.org_name}),
            created_at=lead.created_at,
        ))

    db.commit()
    db.close()

    print("✅ Seed complete!")
    print(f"   {len(lead_objects)} leads | {len(rep_objects)} reps")
    print("   Demo logins:")
    print("     admin@pharmalead.ai / admin123")
    print("     rep@pharmalead.ai   / rep123")

if __name__ == "__main__":
    seed()
