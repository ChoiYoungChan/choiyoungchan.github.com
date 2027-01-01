---
title: "Python"
layout: archive
permalink: categories/python
author_profile: true
sidebar_main: true
---

{% assign posts = site.categories['Python'] | concat: site.categories['python'] | uniq | sort: 'date' | reverse %}
{% for post in posts %} {% include archive-single.html type=page.entries_layout %} {% endfor %}