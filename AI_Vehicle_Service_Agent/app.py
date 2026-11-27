
import re
import uuid
import traceback

from datetime import date as date_class
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    session
)

from config import Config
from database import init_db, get_db

from services.intent_classifier import IntentClassifier
from agents.intent_router import IntentRouter
from agents.availability_agent import AvailabilityAgent


# --------------------------------------------------
# FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)
app.config.from_object(Config)

if not app.config.get("SECRET_KEY"):
    app.config["SECRET_KEY"] = "change-this-development-secret"

init_db(app)


# --------------------------------------------------
# APPOINTMENT AVAILABILITY
# --------------------------------------------------

availability_agent = AvailabilityAgent()


# --------------------------------------------------
# CUSTOMER SESSION MANAGEMENT
# --------------------------------------------------

customer_sessions = {}


def get_customer_agents():

    if "chat_id" not in session:

        session["chat_id"] = str(uuid.uuid4())

    chat_id = session["chat_id"]

    if chat_id not in customer_sessions:

        customer_sessions[chat_id] = {

            "classifier": IntentClassifier(),

            "router": IntentRouter(),

            "history": [],

            "pending_registration_intent": None
        }

    return customer_sessions[chat_id]


# --------------------------------------------------
# CUSTOMER CHAT PROCESSING
# --------------------------------------------------

def process_customer_message(message):

    message = (message or "").strip()

    if not message:

        return "Please enter a message."

    customer = get_customer_agents()

    classifier = customer["classifier"]

    router = customer["router"]

    session_id = session["chat_id"]

    try:

        # ------------------------------------------
        # STEP 1: EXTRACT VEHICLE REGISTRATION
        # ------------------------------------------

        registration_match = re.search(
            r"\b[A-Z]{2}\s?\d{2}\s?[A-Z]{1,2}\s?\d{3,4}\b",
            message.upper()
        )

        registration_no = None

        if registration_match:

            registration_no = (
                registration_match.group(0)
                .replace(" ", "")
                .upper()
            )

        # ------------------------------------------
        # STEP 2: HANDLE PENDING REGISTRATION
        # ------------------------------------------

        pending_request = customer["pending_registration_intent"]

        if pending_request:

            if not registration_no:

                return (
                    "Please provide a valid vehicle "
                    "registration number."
                )

            # Preserve the complete original classification.

            if isinstance(pending_request, dict):

                classification = pending_request.copy()

            else:

                classification = {
                    "intent": pending_request
                }

            classification["registration_no"] = registration_no

            customer["pending_registration_intent"] = None

            result = router.route(
                classification,
                message=message,
                session_id=session_id
            )

            if isinstance(result, dict):

                return result.get(
                    "message",
                    "Request processed."
                )

            return str(result)

        # ------------------------------------------
        # STEP 3: CLASSIFY CUSTOMER MESSAGE
        # ------------------------------------------

        classification = classifier.classify(message)

        if not isinstance(classification, dict):

            return "Sorry, I couldn't understand your request."

        # ------------------------------------------
        # STEP 4: ADD REGISTRATION NUMBER
        # ------------------------------------------

        if registration_no:

            classification["registration_no"] = registration_no

        intent = classification.get(
            "intent",
            "UNKNOWN"
        )

        # ------------------------------------------
        # STEP 5: APPOINTMENT INTENT DETECTION
        # ------------------------------------------

        appointment_keywords = [

            "appointment",
            "book a service",
            "book service",
            "need service",
            "check my vehicle"
        ]

        if (
            intent == "UNKNOWN"
            and any(
                keyword in message.lower()
                for keyword in appointment_keywords
            )
        ):

            intent = "BOOK_APPOINTMENT"

            classification["intent"] = intent

        # ------------------------------------------
        # STEP 6: REGISTRATION-REQUIRED AGENTS
        # ------------------------------------------

        registration_required = {

            "SERVICE_HISTORY",
            "PENDING_FOLLOWUP",
            "COMPLETE_FOLLOWUP",
            "INSURANCE_COST",
            "WARRANTY_CHECK"
        }

        if (
            intent in registration_required
            and not classification.get("registration_no")
        ):

            # Save the complete classification.
            # This preserves followup_id and other extracted fields.

            customer["pending_registration_intent"] = (
                classification.copy()
            )

            if intent == "COMPLETE_FOLLOWUP":

                return (
                    "Please provide your vehicle registration number "
                    "to complete the follow-up."
                )

            return (
                "Please provide your vehicle registration number."
            )

        # ------------------------------------------
        # STEP 7: ROUTE TO INTENT ROUTER
        # ------------------------------------------

        result = router.route(
            classification,
            message=message,
            session_id=session_id
        )

        # ------------------------------------------
        # STEP 8: RETURN AGENT RESPONSE
        # ------------------------------------------

        if isinstance(result, dict):

            return result.get(
                "message",
                "Sorry, I could not process your request."
            )

        return str(result)

    except Exception as error:

        print(
            f"Customer message processing error: {error}"
        )

        traceback.print_exc()

        return (
            "Sorry, something went wrong while processing "
            "your request. Please try again."
        )


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/")
def dashboard():

    db = get_db()

    stats = {

        "customers": db.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0],

        "appointments": db.execute(
            "SELECT COUNT(*) FROM appointments"
        ).fetchone()[0],

        "pending": db.execute(
            "SELECT COUNT(*) FROM followups WHERE status='Pending'"
        ).fetchone()[0],

        "vehicles_in_service": db.execute("""
            SELECT COUNT(*)
            FROM vehicles
            WHERE status NOT IN (
                'Delivered',
                'Ready for Delivery'
            )
        """).fetchone()[0]
    }

    appointments = db.execute("""
        SELECT
            a.*,
            c.name AS customer_name,
            c.phone,
            v.registration_no
        FROM appointments a
        JOIN customers c ON a.customer_id = c.id
        JOIN vehicles v ON a.vehicle_id = v.id
        ORDER BY a.id DESC
        LIMIT 8
    """).fetchall()

    return render_template(
        "dashboard.html",
        stats=stats,
        appointments=appointments
    )


# --------------------------------------------------
# AI CUSTOMER SERVICE ASSISTANT
# --------------------------------------------------

@app.route("/assistant", methods=["GET", "POST"])
def assistant():

    customer = get_customer_agents()

    if request.method == "GET":

        return render_template(
            "assistant.html",
            history=customer["history"]
        )

    if request.is_json:

        data = request.get_json(silent=True) or {}

        message = data.get("message", "")

    else:

        message = request.form.get("message", "")

    message = (message or "").strip()

    if not message:

        answer = "Please enter a message."

    else:

        answer = process_customer_message(message)

        customer["history"].append({

            "role": "user",

            "message": message
        })

        customer["history"].append({

            "role": "assistant",

            "message": answer
        })

    if (
        request.is_json
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    ):

        return jsonify({

            "success": True,

            "answer": answer,

            "history": customer["history"]
        })

    return render_template(
        "assistant.html",
        history=customer["history"]
    )


# --------------------------------------------------
# CLEAR CUSTOMER CHAT
# --------------------------------------------------

@app.route("/assistant/clear", methods=["POST"])
def clear_assistant():

    if "chat_id" in session:

        chat_id = session["chat_id"]

        customer_sessions.pop(chat_id, None)

    session.pop("chat_id", None)

    flash(
        "Chat conversation cleared.",
        "success"
    )

    return redirect(url_for("assistant"))


# --------------------------------------------------
# APPOINTMENTS
# --------------------------------------------------

@app.route("/appointments")
def appointments():

    db = get_db()

    rows = db.execute("""
        SELECT
            a.*,
            c.name AS customer_name,
            c.phone,
            v.registration_no,
            v.model
        FROM appointments a
        JOIN customers c ON a.customer_id = c.id
        JOIN vehicles v ON a.vehicle_id = v.id
        ORDER BY a.service_date DESC, a.service_time DESC
    """).fetchall()

    return render_template(
        "appointments.html",
        appointments=rows
    )


# --------------------------------------------------
# BOOK APPOINTMENT
# --------------------------------------------------

@app.route("/book", methods=["GET", "POST"])
def book():

    db = get_db()

    customers = db.execute(
        "SELECT * FROM customers ORDER BY name"
    ).fetchall()

    vehicles = db.execute("""
        SELECT
            v.*,
            c.name AS customer_name
        FROM vehicles v
        JOIN customers c ON c.id = v.customer_id
        ORDER BY v.registration_no
    """).fetchall()

    if request.method == "POST":

        customer_id = request.form.get(
            "customer_id",
            type=int
        )

        vehicle_id = request.form.get(
            "vehicle_id",
            type=int
        )

        date = request.form.get("service_date", "")

        time = request.form.get("service_time", "")

        service_type = request.form.get(
            "service_type",
            "General Service"
        )

        notes = request.form.get("notes", "")

        if not all([customer_id, vehicle_id, date, time]):

            flash(
                "Please complete all required fields.",
                "danger"
            )

        else:

            
            # Check appointment slot availability.
            is_available = availability_agent.check_slot(
                date,
                time
            )

            if not is_available:

                flash(
                    "This appointment slot is already booked. "
                    "Please select another time.",
                    "warning"
                )

            else:

                # Verify that the selected vehicle belongs
                # to the selected customer.
                vehicle = db.execute(
                    """
                    SELECT id
                    FROM vehicles
                    WHERE id = ? AND customer_id = ?
                    """,
                    (vehicle_id, customer_id)
                ).fetchone()

                if not vehicle:

                    flash(
                        "The selected vehicle does not belong "
                        "to the selected customer.",
                        "danger"
                    )

                else:

                    db.execute("""
                        INSERT INTO appointments
                        (
                            customer_id,
                            vehicle_id,
                            service_date,
                            service_time,
                            service_type,
                            status,
                            notes
                        )
                        VALUES (?, ?, ?, ?, ?, 'Confirmed', ?)
                    """, (
                        customer_id,
                        vehicle_id,
                        date,
                        availability_agent.normalize_time(time),
                        service_type,
                        notes
                    ))

                    db.commit()

                    flash(
                        "Appointment created successfully.",
                        "success"
                    )

                    return redirect(
                        url_for("appointments")
                    )


    return render_template(
    "book.html",
    customers=customers,
    vehicles=vehicles,
    today=date_class.today().isoformat(),
    available_slots=availability_agent.available_slots
)


# --------------------------------------------------
# SERVICE STATUS
# --------------------------------------------------

@app.route("/service-status", methods=["GET", "POST"])
def service_status():

    db = get_db()

    if request.method == "POST":

        registration = request.form.get(
            "registration_no",
            ""
        ).strip().upper()

        vehicle = db.execute("""
            SELECT
                v.*,
                c.name AS customer_name
            FROM vehicles v
            JOIN customers c ON c.id = v.customer_id
            WHERE UPPER(v.registration_no) = ?
        """, (registration,)).fetchone()

        if vehicle:

            history = db.execute("""
                SELECT *
                FROM service_updates
                WHERE vehicle_id = ?
                ORDER BY id DESC
            """, (vehicle["id"],)).fetchall()

            return render_template(
                "service_status.html",
                vehicle=vehicle,
                history=history
            )

        flash(
            "Vehicle registration number not found.",
            "danger"
        )

    return render_template(
        "service_status.html",
        vehicle=None,
        history=[]
    )


# --------------------------------------------------
# FOLLOW-UPS
# --------------------------------------------------

@app.route("/followups")
def followups():

    db = get_db()

    rows = db.execute("""
        SELECT
            f.*,
            c.name AS customer_name,
            c.phone
        FROM followups f
        JOIN customers c ON c.id = f.customer_id
        ORDER BY f.due_date
    """).fetchall()

    return render_template(
        "followups.html",
        followups=rows
    )


@app.route(
    "/followups/<int:followup_id>/complete",
    methods=["POST"]
)
def complete_followup(followup_id):

    db = get_db()

    db.execute(
        "UPDATE followups SET status='Completed' WHERE id=?",
        (followup_id,)
    )

    db.commit()

    flash(
        "Follow-up marked as completed.",
        "success"
    )

    return redirect(url_for("followups"))


# --------------------------------------------------
# PICKUP AND DROP
# --------------------------------------------------

@app.route("/pickup", methods=["GET", "POST"])
def pickup():

    db = get_db()

    if request.method == "POST":

        appointment_id = request.form.get(
            "appointment_id",
            type=int
        )

        address = request.form.get(
            "pickup_address",
            ""
        ).strip()

        preferred_time = request.form.get(
            "preferred_time",
            ""
        ).strip()

        if appointment_id and address and preferred_time:

            db.execute("""
                INSERT INTO pickup_requests
                (
                    appointment_id,
                    pickup_address,
                    preferred_time,
                    status
                )
                VALUES (?, ?, ?, 'Requested')
            """, (
                appointment_id,
                address,
                preferred_time
            ))

            db.commit()

            flash(
                "Pickup request saved. Staff confirmation is still required.",
                "success"
            )

            return redirect(url_for("pickup"))

        flash(
            "Please complete all fields.",
            "danger"
        )

    appts = db.execute("""
        SELECT
            a.id,
            a.service_date,
            a.service_time,
            c.name,
            v.registration_no
        FROM appointments a
        JOIN customers c ON c.id = a.customer_id
        JOIN vehicles v ON v.id = a.vehicle_id
        ORDER BY a.id DESC
    """).fetchall()

    requests = db.execute("""
        SELECT
            p.*,
            c.name AS customer_name,
            v.registration_no
        FROM pickup_requests p
        JOIN appointments a ON a.id = p.appointment_id
        JOIN customers c ON c.id = a.customer_id
        JOIN vehicles v ON v.id = a.vehicle_id
        ORDER BY p.id DESC
    """).fetchall()

    return render_template(
        "pickup.html",
        appointments=appts,
        requests=requests
    )


# --------------------------------------------------
# APPOINTMENT AVAILABILITY API
# --------------------------------------------------

@app.route("/api/availability")
def api_availability():

    date = request.args.get("date", "")

    return jsonify(
        availability_agent.list_slots(date)
    )


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(debug=True)
