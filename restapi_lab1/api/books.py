from flask import request
from flask_restful import Resource

from schemas.book import validate_book_data, BOOK_STATUSES
from services import book_service


class BookListResource(Resource):
    def get(self):
        """
        Get all books
        ---
        tags:
          - Books
        parameters:
          - name: status
            in: query
            type: string
            required: false
            enum: [available, issued]
          - name: author
            in: query
            type: string
            required: false
          - name: sort_by
            in: query
            type: string
            required: false
            enum: [title, year]
          - name: sort_order
            in: query
            type: string
            required: false
            enum: [asc, desc]
          - name: limit
            in: query
            type: integer
            required: false
            default: 10
          - name: offset
            in: query
            type: integer
            required: false
            default: 0
        responses:
          200:
            description: List of books
        """

        status = request.args.get("status")
        author = request.args.get("author")
        sort_by = request.args.get("sort_by")
        sort_order = request.args.get("sort_order", "asc")

        try:
            limit = int(request.args.get("limit", 10))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return {"message": "limit and offset must be integers"}, 400

        if status is not None and status not in BOOK_STATUSES:
            return {"message": "Invalid status"}, 400

        if sort_by is not None and sort_by not in ["title", "year"]:
            return {"message": "sort_by must be title or year"}, 400

        if sort_order not in ["asc", "desc"]:
            return {"message": "sort_order must be asc or desc"}, 400

        if limit < 1 or limit > 100:
            return {"message": "limit must be between 1 and 100"}, 400

        if offset < 0:
            return {"message": "offset must be greater than or equal to 0"}, 400

        books = book_service.get_books(
            status=status,
            author=author,
            sort_by=sort_by,
            sort_order=sort_order,
            limit=limit,
            offset=offset
        )

        return books, 200

    def post(self):
        """
        Create book
        ---
        tags:
          - Books
        parameters:
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - title
                - author
                - description
                - status
                - year
              properties:
                title:
                  type: string
                  example: Kobzar
                author:
                  type: string
                  example: Taras Shevchenko
                description:
                  type: string
                  example: Collection of poems
                status:
                  type: string
                  enum: [available, issued]
                  example: available
                year:
                  type: integer
                  example: 1840
        responses:
          201:
            description: Book created
          400:
            description: Validation error
        """

        data = request.get_json(silent=True)

        is_valid, error = validate_book_data(data)

        if not is_valid:
            return {"message": error}, 400

        created_book = book_service.create_book(data)

        return created_book, 201


class BookResource(Resource):
    def get(self, book_id):
        """
        Get book by ID
        ---
        tags:
          - Books
        parameters:
          - name: book_id
            in: path
            type: string
            required: true
        responses:
          200:
            description: Book found
          404:
            description: Book not found
        """

        book = book_service.get_book(book_id)

        if book is None:
            return {"message": "Book not found"}, 404

        return book, 200

    def delete(self, book_id):
        """
        Delete book
        ---
        tags:
          - Books
        parameters:
          - name: book_id
            in: path
            type: string
            required: true
        responses:
          204:
            description: Book deleted
        """

        book_service.delete_book(book_id)

        return "", 204