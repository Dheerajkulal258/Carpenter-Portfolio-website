from urllib.parse import quote

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    request,
    flash,
    abort,
    jsonify,
    current_app
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from bson.objectid import ObjectId

from extensions import mongo

from models import (
    Customer,
    Carpenter
)

from ai_suggestions import generate_suggested_message


customer_bp = Blueprint(
    "customer",
    __name__
)
from datetime import datetime



# ---------- Landing ----------


@customer_bp.route("/")
def landing():


    if current_user.is_authenticated and isinstance(current_user, Customer):

        return redirect(
            url_for(
                "customer.dashboard"
            )
        )



    try:
        categories = list(mongo.db.categories.find())
    except Exception as e:
        current_app.logger.warning(f"Could not fetch categories: {e}")
        categories = []

    try:
        featured = list(
            mongo.db.works.find()
            .sort("created_at", -1)
            .limit(6)
        )
    except Exception as e:
        current_app.logger.warning(f"Could not fetch featured works: {e}")
        featured = []


    return render_template(

        "customer/landing.html",

        categories=categories,

        featured=featured

    )



# ---------- Register ----------


@customer_bp.route(
    "/register",
    methods=["GET","POST"]
)
def register():


    if request.method=="POST":


        name=request.form.get(
            "name",
            ""
        ).strip()


        email=request.form.get(
            "email",
            ""
        ).strip().lower()



        phone=request.form.get(
            "phone",
            ""
        )


        password=request.form.get(
            "password",
            ""
        )


        confirm=request.form.get(
            "confirm_password",
            ""
        )



        if not name or not email or not password:

            flash(
                "Name, email and password required",
                "error"
            )

            return render_template(
                "customer/register.html"
            )



        if password != confirm:

            flash(
                "Passwords do not match",
                "error"
            )

            return render_template(
                "customer/register.html"
            )



        exists=mongo.db.customers.find_one(
            {
                "email":email
            }
        )



        if exists:

            flash(
                "Email already exists",
                "error"
            )

            return render_template(
                "customer/register.html"
            )



        from werkzeug.security import generate_password_hash



        result=mongo.db.customers.insert_one({

            "name":name,

            "email":email,

            "phone":phone,

            "password_hash":
                generate_password_hash(password)

        })



        customer_data=mongo.db.customers.find_one(

            {
                "_id":result.inserted_id
            }

        )



        login_user(
            Customer(customer_data)
        )


        flash(
            "Account created",
            "success"
        )



        return redirect(
            url_for(
                "customer.dashboard"
            )
        )



    return render_template(
        "customer/register.html"
    )




# ---------- Login ----------


@customer_bp.route(
    "/login",
    methods=["GET","POST"]
)
def login():


    if request.method=="POST":


        email=request.form.get(
            "email",
            ""
        ).strip().lower()



        password=request.form.get(
            "password",
            ""
        )



        data=mongo.db.customers.find_one(

            {
                "email":email
            }

        )



        if data:


            customer=Customer(data)



            if customer.check_password(password):


                login_user(customer)


                next_page=request.args.get(
                    "next"
                )


                return redirect(

                    next_page or
                    url_for(
                        "customer.dashboard"
                    )

                )



        flash(
            "Incorrect email or password",
            "error"
        )



    return render_template(
        "customer/login.html"
    )



@customer_bp.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(
        url_for(
            "customer.landing"
        )
    )



# ---------- Customer check ----------


def _require_customer():

    if not isinstance(current_user, Customer):

        abort(403)



# ---------- Dashboard ----------


@customer_bp.route("/dashboard")
@login_required
def dashboard():


    _require_customer()



    categories=list(

        mongo.db.categories.find()

    )



    recent_works=list(

        mongo.db.works.find()
        .sort(
            "created_at",
            -1
        )
        .limit(8)

    )



    return render_template(

        "customer/dashboard.html",

        categories=categories,

        recent_works=recent_works

    )



# ---------- Category ----------


@customer_bp.route(
    "/category/<slug>"
)
@login_required
def category_view(slug):


    _require_customer()



    category=mongo.db.categories.find_one(

        {
            "slug":slug
        }

    )


    if not category:

        abort(404)



    works=list(

        mongo.db.works.find(

            {
                "category_id":
                    category["_id"]
            }

        )

        .sort(
            "created_at",
            -1
        )

    )


    return render_template(

        "customer/category.html",

        category=category,

        works=works

    )



# ---------- Work Details ----------


@customer_bp.route(
    "/work/<work_id>"
)
@login_required
def work_detail(work_id):


    _require_customer()



    work=mongo.db.works.find_one(

        {
            "_id":ObjectId(work_id)
        }

    )



    if not work:

        abort(404)



    carpenter_data=mongo.db.carpenters.find_one()



    carpenter = None

    if carpenter_data:

        carpenter=Carpenter(carpenter_data)



    comments=list(

        mongo.db.comments.find(

            {
                "work_id":
                    ObjectId(work_id)
            }

        )
        .sort(
            "created_at",
            -1
        )

    )



    return render_template(

        "customer/work_detail.html",

        work=work,

        carpenter=carpenter,

        comments=comments

    )

    # ---------- Like System ----------


@customer_bp.route(
    "/work/<work_id>/like",
    methods=["POST"]
)
@login_required
def toggle_like(work_id):

    _require_customer()


    work = mongo.db.works.find_one(
        {
            "_id": ObjectId(work_id)
        }
    )


    if not work:
        abort(404)



    existing = mongo.db.likes.find_one(

        {
            "work_id": ObjectId(work_id),

            "customer_id": ObjectId(current_user.id)

        }

    )



    if existing:

        mongo.db.likes.delete_one(

            {
                "_id": existing["_id"]
            }

        )


    else:

        mongo.db.likes.insert_one({

            "work_id":
                ObjectId(work_id),

            "customer_id":
                ObjectId(current_user.id),

            "created_at":
                datetime.utcnow()

        })



    return redirect(

        url_for(

            "customer.work_detail",

            work_id=work_id

        )

    )




# ---------- Comments ----------


@customer_bp.route(
    "/work/<work_id>/comment",
    methods=["POST"]
)
@login_required
def add_comment(work_id):


    _require_customer()



    work=mongo.db.works.find_one(

        {
            "_id":ObjectId(work_id)
        }

    )



    if not work:

        abort(404)



    text=request.form.get(
        "text",
        ""
    ).strip()



    if text:


        mongo.db.comments.insert_one({

            "work_id":
                ObjectId(work_id),

            "customer_id":
                ObjectId(current_user.id),

            "text":
                text,

            "created_at":
                datetime.utcnow()

        })


        flash(
            "Comment posted",
            "success"
        )



    return redirect(

        url_for(

            "customer.work_detail",

            work_id=work_id

        )

    )




# ---------- WhatsApp Enquiry ----------


@customer_bp.route(
    "/work/<work_id>/enquire",
    methods=["POST"]
)
@login_required
def enquire(work_id):


    _require_customer()



    work=mongo.db.works.find_one(

        {
            "_id":
                ObjectId(work_id)
        }

    )



    if not work:

        abort(404)



    carpenter_data=mongo.db.carpenters.find_one()



    message=request.form.get(
        "message",
        ""
    ).strip()



    default_message=(

        f'Hi, I am interested in your work '
        f'"{work["title"]}". '
        f'Could we discuss this?'

    )



    base_message = message or default_message



    site_base_url=current_app.config.get(
        "SITE_BASE_URL"
    )



    if site_base_url:


        image_url=(

            f"{site_base_url}/static/uploads/"
            f"{work['image_filename']}"

        )


    else:


        image_url=url_for(

            "static",

            filename=
            "uploads/" + work["image_filename"],

            _external=True

        )



    full_message=(

        base_message +

        "\n\nHere is the design photo:\n" +

        image_url

    )



    mongo.db.enquiries.insert_one({

        "work_id":
            ObjectId(work_id),

        "customer_id":
            ObjectId(current_user.id),

        "message":
            base_message,

        "created_at":
            datetime.utcnow()

    })



    if carpenter_data:


        carpenter=Carpenter(
            carpenter_data
        )


        if carpenter.whatsapp_number:


            wa_url=(

                f"https://wa.me/"
                f"{carpenter.whatsapp_number}"
                f"?text={quote(full_message)}"

            )


            return redirect(
                wa_url
            )



    flash(

        "Enquiry recorded but WhatsApp is not configured",

        "info"

    )


    return redirect(

        url_for(

            "customer.work_detail",

            work_id=work_id

        )

    )




# ---------- AI Suggested Message ----------


@customer_bp.route(
    "/work/<work_id>/suggest-message",
    methods=["POST"]
)
@login_required
def suggest_message(work_id):


    _require_customer()



    work=mongo.db.works.find_one(

        {
            "_id":
                ObjectId(work_id)
        }

    )


    if not work:

        abort(404)



    carpenter_data=mongo.db.carpenters.find_one()



    carpenter=None


    if carpenter_data:

        carpenter=Carpenter(
            carpenter_data
        )



    try:

        suggestion=generate_suggested_message(
            work,
            carpenter
        )


    except Exception:


        suggestion=(

            f'Hi, I am interested in '
            f'"{work["title"]}". '
            f'Could we discuss this?'

        )



    return jsonify({

        "message":
            suggestion

    })