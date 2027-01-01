---
layout: single
lang: en
locale: en-US
title: "Python web development: build with Django, Flask and FastAPI"
excerpt: "Compare Python web frameworks, create working routes, templates, models and validated APIs."
description: "Compare Python web frameworks, create working routes, templates, models and validated APIs."
permalink: /en/python/python-web/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Web fundamentals

A browser or other client communicates with a server over HTTP. HTML structures the page, CSS styles it and JavaScript adds behavior. Python frameworks reduce repetitive server implementation.

- Django provides full-stack facilities including ORM, templates and admin.
- Flask is lightweight and extensible.
- FastAPI offers typed API design, data validation and ASGI asynchronous support.

## 1. Django

### Set up a project and app

```bash
pip install django
django-admin startproject myproject
cd myproject
python manage.py startapp myapp
```

Activate a virtual environment first and add "myapp" to INSTALLED_APPS in myproject/settings.py.

### Model

```python
# myapp/models.py
from django.db import models

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

### View

```python
# myapp/views.py
from django.shortcuts import render
from .models import Post

def post_list(request):
    posts = Post.objects.all()
    return render(request, 'myapp/post_list.html', {'posts': posts})
```

### Template

Create myapp/templates/myapp/post_list.html.

{% raw %}
```html
{% for post in posts %}
    <h2>{{ post.title }}</h2>
    <p>{{ post.content }}</p>
{% endfor %}
```
{% endraw %}

### URL routing

```python
# myproject/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('myapp/', include('myapp.urls')),
]

# myapp/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.post_list, name='post_list'),
]
```

The two marked files must be separate.

### Migrations and admin

```bash
python manage.py makemigrations
python manage.py migrate
```

```python
# myapp/admin.py
from django.contrib import admin
from .models import Post

admin.site.register(Post)
```

Run python manage.py createsuperuser and python manage.py runserver for local testing. Add a post through /admin/ and verify /myapp/.

## 2. Flask

```bash
pip install flask
```

```python
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def hello():
    return render_template("hello.html")

@app.route("/posts")
def post_list():
    return render_template("post_list.html", posts=["Post 1", "Post 2", "Post 3"])

if __name__ == "__main__":
    app.run(debug=True)
```

Create templates/hello.html containing an HTML greeting and templates/post_list.html:

{% raw %}
```html
{% for post in posts %}
    <h2>{{ post }}</h2>
{% endfor %}
```
{% endraw %}

Run python app.py locally and inspect both routes. Debug mode must not be enabled on a public server. Extensions such as Flask-SQLAlchemy can integrate a database.

## 3. FastAPI

```bash
pip install fastapi uvicorn
```

```python
# main.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}
```

Add a typed path and optional query parameter:

```python
@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}
```

### Validation

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
def create_item(item: Item):
    return item
```

### Async endpoint

```python
import asyncio

async def async_function():
    await asyncio.sleep(1)
    return "Async Result"

@app.get("/async")
async def read_async():
    result = await async_function()
    return {"result": result}
```

Save in main.py and launch uvicorn main:app --reload locally, then visit /docs. Valid requests produce structured JSON and invalid data receives validation errors.

## 4. Advanced topics

REST is an architectural style built around resources and uniform interfaces; WebSockets support bidirectional communication. Protect against CSRF, XSS, injection and authorization mistakes, validate input, and manage secrets outside source. Deploy using a production WSGI/ASGI server appropriate to the framework, TLS, logs and monitoring. A cloud provider alone does not establish security or scalability.

## 5. Choose a framework

Django suits apps needing integrated database and admin, Flask small customizable applications, and FastAPI typed APIs. Build local smoke tests and measure relevant traffic patterns before selecting architecture.

## References

- [Django tutorial](https://docs.djangoproject.com/en/stable/intro/tutorial01/)
- [Flask quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
