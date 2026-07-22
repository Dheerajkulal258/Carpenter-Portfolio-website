"""
Generates a suggested enquiry message for a customer to send about a work.

Uses Claude API if ANTHROPIC_API_KEY is available.
Otherwise uses a rule-based template.
"""


import os

from extensions import mongo
from bson.objectid import ObjectId



def generate_suggested_message(work, carpenter):

    api_key = os.environ.get(
        "ANTHROPIC_API_KEY"
    )


    if api_key:

        try:

            return _generate_with_claude(
                work,
                carpenter,
                api_key
            )

        except Exception:

            pass


    return _generate_template(
        work,
        carpenter
    )




def _get_category_name(work):

    category = mongo.db.categories.find_one(

        {
            "_id":
                work["category_id"]
        }

    )


    if category:

        return category.get(
            "name",
            "General"
        )


    return "General"




def _generate_with_claude(work, carpenter, api_key):

    import anthropic


    client = anthropic.Anthropic(
        api_key=api_key
    )



    business_name = (

        carpenter.business_name

        if carpenter and carpenter.business_name

        else "the carpenter"

    )



    category_name = _get_category_name(
        work
    )



    prompt=(

        "Write a short, friendly enquiry message "
        "(2-3 sentences) that a customer can send "
        f"on WhatsApp to a carpenter called "
        f'"{business_name}". '

        f'The work is "{work.get("title")}" '
        f'in the "{category_name}" category. '

        f'Material: {work.get("material","not specified")}. '

        f'Dimensions: {work.get("dimensions","not specified")}. '

        f'Description: {work.get("description","none")}. '

        "The customer wants a similar design made "
        "for their home. Keep it natural and below "
        "400 characters. Reply only with message text."

    )



    response = client.messages.create(

        model="claude-sonnet-4-6",

        max_tokens=200,

        messages=[

            {
                "role":"user",
                "content":prompt
            }

        ]

    )



    text="\n".join(

        block.text

        for block in response.content

        if getattr(block,"type",None)=="text"

    ).strip()



    if not text:

        raise ValueError(
            "Empty Claude response"
        )


    return text




def _generate_template(work, carpenter):


    specs=[]


    if work.get("material"):

        specs.append(

            f"in {work['material']}"

        )



    if work.get("dimensions"):

        specs.append(

            f"around {work['dimensions']}"

        )



    spec_text=" ".join(
        specs
    )



    name=(

        carpenter.business_name

        if carpenter and carpenter.business_name

        else "there"

    )



    category_name=_get_category_name(
        work
    )



    lines=[

        f'Hi {name}, I really like your "{work.get("title")}" piece from the {category_name} collection.'

    ]



    if spec_text:

        lines.append(

            f"I'm hoping to get something similar {spec_text} made for my own home."

        )

    else:

        lines.append(

            "I'm hoping to get something similar made for my own home."

        )



    lines.append(

        "Could you let me know if you would be able to take this on and the approximate cost?"

    )



    return " ".join(lines)