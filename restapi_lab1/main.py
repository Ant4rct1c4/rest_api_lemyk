from flask import Flask
from flask_restful import Api
from flasgger import Swagger

from api.books import BookListResource, BookResource


app = Flask(__name__)
api = Api(app)


swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Library API Lab 5",
        "description": "REST API for library using Flask-RESTful and Flasgger",
        "version": "5.0.0"
    },
    "basePath": "/",
    "schemes": [
        "http"
    ]
}


swagger = Swagger(app, template=swagger_template)


@app.route("/")
def root():
    return {
        "message": "Library API Lab 5 is running",
        "swagger": "/apidocs"
    }


api.add_resource(BookListResource, "/books")
api.add_resource(BookResource, "/books/<string:book_id>")


if __name__ == "__main__":
    app.run(debug=True)