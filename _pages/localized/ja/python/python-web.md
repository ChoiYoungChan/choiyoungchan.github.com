---
layout: single
lang: ja
locale: ja-JP
title: "Python Web開発：Django、Flask、FastAPIで構築する"
excerpt: "Webフレームワークを比較し、動作するルート、テンプレート、モデル、検証付きAPIを作成します。"
description: "Webフレームワークを比較し、動作するルート、テンプレート、モデル、検証付きAPIを作成します。"
permalink: /ja/python/python-web/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Web開発の基礎

ブラウザなどのクライアントはHTTPでサーバーと通信します。HTMLは構造、CSSはスタイル、JavaScriptは動作を担当します。Pythonのフレームワークはサーバー実装の繰り返しを減らします。

- Django：ORM、テンプレート、管理画面などを統合。
- Flask：軽量で拡張可能。
- FastAPI：型付きAPI設計、データ検証、ASGI非同期処理。

## 1. Django

### プロジェクトとアプリの生成

```bash
pip install django
django-admin startproject myproject
cd myproject
python manage.py startapp myapp
```

仮想環境を有効にし、myproject/settings.pyのINSTALLED_APPSに"myapp"を追加します。

### モデル

```python
# myapp/models.py
from django.db import models

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

### ビュー

```python
# myapp/views.py
from django.shortcuts import render
from .models import Post

def post_list(request):
    posts = Post.objects.all()
    return render(request, 'myapp/post_list.html', {'posts': posts})
```

### テンプレート

myapp/templates/myapp/post_list.htmlを作成します。

{% raw %}
```html
{% for post in posts %}
    <h2>{{ post.title }}</h2>
    <p>{{ post.content }}</p>
{% endfor %}
```
{% endraw %}

### URLルーティング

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

コメントで示した二つのファイルを分けて保存します。

### マイグレーションと管理画面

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

ローカルでpython manage.py createsuperuser、python manage.py runserverを実行します。/admin/から投稿を追加し、/myapp/を確認します。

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

HTMLの挨拶文をtemplates/hello.htmlに保存し、templates/post_list.htmlを作成します。

{% raw %}
```html
{% for post in posts %}
    <h2>{{ post }}</h2>
{% endfor %}
```
{% endraw %}

ローカルでpython app.pyを実行して二つの経路を確認します。公開サーバーでdebugモードを有効にしないでください。Flask-SQLAlchemyなどの拡張でDBを連携できます。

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

型付きパスと任意のクエリパラメータを追加します。

```python
@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}
```

### データ検証

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
def create_item(item: Item):
    return item
```

### 非同期エンドポイント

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

main.pyに保存しuvicorn main:app --reloadをローカルで起動し、/docsにアクセスします。正常な要求は構造化JSONを返し、不正データには検証エラーを返します。

## 4. 応用

RESTは資源と統一インターフェースを中心とするアーキテクチャスタイルです。WebSocketは双方向通信を可能にします。CSRF、XSS、インジェクション、認可ミスを防ぎ、入力検証と秘密値の管理を行います。フレームワークに適した本番WSGI/ASGIサーバー、TLS、ログ、監視を使用します。クラウドに置くだけでは安全性やスケーラビリティは保証されません。

## 5. 選択基準

統合DB・管理機能を要するアプリにはDjango、軽量で自由度を求めるならFlask、型付きAPIにはFastAPIが向いています。ローカルのスモークテストと負荷計測を行って選びます。

## 参考資料

- [Django tutorial](https://docs.djangoproject.com/en/stable/intro/tutorial01/)
- [Flask quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
