import os
import uuid
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    request,
    flash,
    abort,
    current_app
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.utils import secure_filename
from bson.objectid import ObjectId

from extensions import mongo
from models import Carpenter


carpenter_bp = Blueprint(
    "carpenter",
    __name__,
    url_prefix="/admin"
)


# ---------------- Helpers ----------------

def _require_carpenter():

    if not isinstance(current_user, Carpenter):
        abort(403)



def _allowed_file(filename):

    ext = filename.rsplit(".",1)[-1].lower()

    return ext in current_app.config["ALLOWED_EXTENSIONS"]



def _save_photo(file_storage):

    if not file_storage or file_storage.filename == "":
        return None


    if not _allowed_file(file_storage.filename):
        return None


    ext = file_storage.filename.rsplit(".",1)[-1].lower()

    unique_name = f"{uuid.uuid4().hex}.{ext}"

    safe_name = secure_filename(unique_name)


    path = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        safe_name
    )


    file_storage.save(path)

    return safe_name



# ---------------- Setup ----------------


@carpenter_bp.route("/setup", methods=["GET","POST"])
def setup():


    if mongo.db.carpenters.find_one():

        flash(
            "Setup already completed. Please login.",
            "info"
        )

        return redirect(
            url_for("carpenter.login")
        )


    if request.method=="POST":


        username=request.form.get(
            "username",
            ""
        ).strip()


        password=request.form.get(
            "password",
            ""
        )


        confirm=request.form.get(
            "confirm_password",
            ""
        )


        business_name=request.form.get(
            "business_name",
            "Master Carpenter"
        )


        whatsapp=request.form.get(
            "whatsapp_number",
            ""
        )


        if not username or not password:

            flash(
                "Username and password required",
                "error"
            )

            return render_template(
                "carpenter/setup.html"
            )


        if password != confirm:

            flash(
                "Passwords do not match",
                "error"
            )

            return render_template(
                "carpenter/setup.html"
            )



        from werkzeug.security import generate_password_hash


        mongo.db.carpenters.insert_one({

            "username":username,

            "password_hash":
                generate_password_hash(password),

            "business_name":business_name,

            "whatsapp_number":whatsapp

        })


        flash(
            "Admin account created",
            "success"
        )


        return redirect(
            url_for("carpenter.login")
        )


    return render_template(
        "carpenter/setup.html"
    )



# ---------------- Login ----------------


@carpenter_bp.route(
    "/login",
    methods=["GET","POST"]
)
def login():


    if not mongo.db.carpenters.find_one():

        return redirect(
            url_for("carpenter.setup")
        )



    if request.method=="POST":


        username=request.form.get(
            "username"
        )


        password=request.form.get(
            "password"
        )



        data=mongo.db.carpenters.find_one(
            {
                "username":username
            }
        )



        if data:


            admin=Carpenter(data)


            if admin.check_password(password):

                login_user(admin)


                return redirect(
                    url_for(
                        "carpenter.dashboard"
                    )
                )


        flash(
            "Incorrect username or password",
            "error"
        )


    return render_template(
        "carpenter/login.html"
    )



@carpenter_bp.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(
        url_for(
            "carpenter.login"
        )
    )



# ---------------- Dashboard ----------------


@carpenter_bp.route("/dashboard")
@login_required
def dashboard():

    _require_carpenter()


    works=list(
        mongo.db.works.find()
        .sort(
            "created_at",
            -1
        )
    )


    total_likes=mongo.db.likes.count_documents({})


    total_comments=mongo.db.comments.count_documents({})


    total_enquiries=mongo.db.enquiries.count_documents({})



    enquiries=list(

        mongo.db.enquiries.find()
        .sort(
            "created_at",
            -1
        )
        .limit(10)

    )


    return render_template(

        "carpenter/dashboard.html",

        works=works,

        total_likes=total_likes,

        total_comments=total_comments,

        total_enquiries=total_enquiries,

        recent_enquiries=enquiries

    )



# ---------------- Works ----------------


@carpenter_bp.route("/works")
@login_required
def works_list():

    _require_carpenter()


    works=list(
        mongo.db.works.find()
        .sort(
            "created_at",
            -1
        )
    )


    return render_template(
        "carpenter/works_list.html",
        works=works
    )



@carpenter_bp.route(
    "/works/add",
    methods=["GET","POST"]
)
@login_required
def work_add():


    _require_carpenter()



    categories=list(
        mongo.db.categories.find()
    )



    if request.method=="POST":


        title=request.form.get(
            "title"
        )


        description=request.form.get(
            "description",
            ""
        )


        material=request.form.get(
            "material",
            ""
        )


        dimensions=request.form.get(
            "dimensions",
            ""
        )


        category_id=request.form.get(
            "category_id"
        )



        photo=request.files.get(
            "photo"
        )



        filename=_save_photo(photo)



        if not filename:

            flash(
                "Invalid image",
                "error"
            )

            return render_template(
                "carpenter/work_form.html",
                categories=categories
            )



        mongo.db.works.insert_one({

            "title":title,

            "description":description,

            "material":material,

            "dimensions":dimensions,

            "category_id":ObjectId(category_id),

            "image_filename":filename,

            "created_at":datetime.utcnow()

        })



        flash(
            "Work added",
            "success"
        )


        return redirect(
            url_for(
                "carpenter.works_list"
            )
        )



    return render_template(
        "carpenter/work_form.html",
        categories=categories
    )

    # ---------------- Edit Work ----------------


@carpenter_bp.route(
    "/works/<work_id>/edit",
    methods=["GET","POST"]
)
@login_required
def work_edit(work_id):

    _require_carpenter()


    work = mongo.db.works.find_one(
        {
            "_id": ObjectId(work_id)
        }
    )


    if not work:
        abort(404)



    categories=list(
        mongo.db.categories.find()
    )



    if request.method=="POST":


        update_data={

            "title":
                request.form.get(
                    "title",
                    work["title"]
                ),

            "description":
                request.form.get(
                    "description",
                    ""
                ),

            "material":
                request.form.get(
                    "material",
                    ""
                ),

            "dimensions":
                request.form.get(
                    "dimensions",
                    ""
                )

        }



        category_id=request.form.get(
            "category_id"
        )


        if category_id:

            update_data["category_id"] = ObjectId(
                category_id
            )



        photo=request.files.get(
            "photo"
        )



        if photo and photo.filename:


            filename=_save_photo(photo)


            if filename:

                update_data["image_filename"]=filename


            else:

                flash(
                    "Invalid image. Old image kept.",
                    "error"
                )



        mongo.db.works.update_one(

            {
                "_id":ObjectId(work_id)
            },

            {
                "$set":update_data
            }

        )


        flash(
            "Work updated",
            "success"
        )


        return redirect(
            url_for(
                "carpenter.works_list"
            )
        )



    return render_template(

        "carpenter/work_form.html",

        categories=categories,

        work=work

    )



# ---------------- Delete Work ----------------


@carpenter_bp.route(
    "/works/<work_id>/delete",
    methods=["POST"]
)
@login_required
def work_delete(work_id):


    _require_carpenter()



    mongo.db.works.delete_one(

        {
            "_id":ObjectId(work_id)
        }

    )


    # remove related data

    mongo.db.likes.delete_many(
        {
            "work_id":ObjectId(work_id)
        }
    )


    mongo.db.comments.delete_many(
        {
            "work_id":ObjectId(work_id)
        }
    )


    mongo.db.enquiries.delete_many(
        {
            "work_id":ObjectId(work_id)
        }
    )


    flash(
        "Work deleted",
        "success"
    )


    return redirect(
        url_for(
            "carpenter.works_list"
        )
    )



# ---------------- Category CRUD ----------------


@carpenter_bp.route(
    "/categories",
    methods=["GET","POST"]
)
@login_required
def categories():

    _require_carpenter()



    if request.method=="POST":


        name=request.form.get(
            "name",
            ""
        ).strip()



        description=request.form.get(
            "description",
            ""
        )



        if name:


            slug=name.lower().replace(
                " ",
                "-"
            )



            exists=mongo.db.categories.find_one(

                {
                    "slug":slug
                }

            )



            if exists:


                flash(
                    "Category already exists",
                    "error"
                )


            else:


                mongo.db.categories.insert_one({

                    "name":name,

                    "slug":slug,

                    "description":description

                })


                flash(
                    "Category added",
                    "success"
                )



        return redirect(
            url_for(
                "carpenter.categories"
            )
        )




    all_categories=list(

        mongo.db.categories.find()

    )


    return render_template(

        "carpenter/categories.html",

        categories=all_categories

    )



@carpenter_bp.route(
    "/categories/<category_id>/delete",
    methods=["POST"]
)
@login_required
def category_delete(category_id):


    _require_carpenter()



    mongo.db.categories.delete_one(

        {
            "_id":ObjectId(category_id)
        }

    )



    mongo.db.works.delete_many(

        {
            "category_id":ObjectId(category_id)
        }

    )


    flash(
        "Category deleted",
        "success"
    )


    return redirect(

        url_for(
            "carpenter.categories"
        )

    )



# ---------------- Settings ----------------


@carpenter_bp.route(
    "/settings",
    methods=["GET","POST"]
)
@login_required
def settings():


    _require_carpenter()



    admin=current_user



    if request.method=="POST":


        update_data={


            "business_name":

                request.form.get(
                    "business_name",
                    admin.business_name
                ),


            "whatsapp_number":

                request.form.get(
                    "whatsapp_number",
                    ""
                )

        }



        new_password=request.form.get(
            "new_password",
            ""
        )



        if new_password:


            from werkzeug.security import generate_password_hash


            update_data["password_hash"]=generate_password_hash(
                new_password
            )



        mongo.db.carpenters.update_one(

            {
                "_id":ObjectId(admin.id)
            },

            {
                "$set":update_data
            }

        )



        flash(
            "Settings updated",
            "success"
        )


        return redirect(
            url_for(
                "carpenter.settings"
            )
        )



    return render_template(

        "carpenter/settings.html",

        admin=admin

    )