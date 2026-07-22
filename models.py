from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import mongo, login_manager


class Carpenter(UserMixin):

    collection = "carpenters"


    def __init__(self, data):

        self.id = str(data["_id"])
        self.username = data["username"]
        self.password_hash = data["password_hash"]
        self.business_name = data.get(
            "business_name",
            "Master Carpenter"
        )
        self.whatsapp_number = data.get(
            "whatsapp_number",
            ""
        )


    def set_password(self,password):

        self.password_hash = generate_password_hash(password)


    def check_password(self,password):

        return check_password_hash(
            self.password_hash,
            password
        )


    def get_id(self):

        return f"carpenter:{self.id}"



class Customer(UserMixin):

    collection="customers"


    def __init__(self,data):

        self.id=str(data["_id"])
        self.name=data["name"]
        self.email=data["email"]
        self.phone=data.get("phone","")
        self.password_hash=data["password_hash"]


    def set_password(self,password):

        self.password_hash=generate_password_hash(password)


    def check_password(self,password):

        return check_password_hash(
            self.password_hash,
            password
        )


    def get_id(self):

        return f"customer:{self.id}"



class Category:


    collection="categories"



class Work:


    collection="works"



class Like:


    collection="likes"



class Comment:


    collection="comments"



class Enquiry:


    collection="enquiries"



@login_manager.user_loader
def load_user(prefixed_id):

    try:
        kind, uid = prefixed_id.split(":",1)

    except:

        return None


    from bson.objectid import ObjectId


    if kind=="customer":

        data=mongo.db.customers.find_one(
            {"_id":ObjectId(uid)}
        )

        if data:
            return Customer(data)


    if kind=="carpenter":

        data=mongo.db.carpenters.find_one(
            {"_id":ObjectId(uid)}
        )

        if data:
            return Carpenter(data)


    return None