---
layout: single
lang: en
locale: en-US
title: "Markdown syntax and usage: a practical writing reference"
excerpt: "Write readable Markdown with headings, lists, quotes, fenced code, links, images and correct line breaks."
description: "Write readable Markdown with headings, lists, quotes, fenced code, links, images and correct line breaks."
permalink: /en/git/markdown/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-21
last_modified_at: 2027-01-01
---

## Why Markdown?
[Markdown](https://www.markdownguide.org/getting-started/) is a lightweight plain-text markup system. It is compact, editable without specialized software, convertible to several formats, version-control friendly, and supported in many tools. Its limitations are that renderers vary and not every HTML feature has a Markdown equivalent. CommonMark provides a common specification; GitHub Flavored Markdown (GFM) adds extensions such as tables and strikethrough.

## Headings
The setext style creates level 1 and 2 headings with underlines. ATX syntax uses 1–6 hash symbols, followed by a space.

~~~markdown
This is an H1
=============
This is an H2
-------------
# This is an H1
## This is an H2
### This is an H3
#### This is an H4
##### This is an H5
###### This is an H6
~~~

A seventh level is not defined. Use heading levels in logical order rather than purely for appearance.

## Block quotes and lists
~~~markdown
> First quote
> > Nested quote
> > > Third level
> 
> - A list in the quote
~~~

Ordered lists use a number and dot; unordered lists use *, + or -. Renderers normally increment ordered list numbers from the first marker, even if later source numbers differ. They do not sort list items.

~~~markdown
1. First
2. Second
3. Third

- Golden retriever
  - Affectionate
    - Cute

* Item
  * Nested item
~~~

Indent continuation paragraphs and nested lists consistently to avoid unintended paragraph breaks.

## Code
Indented code uses four spaces or a tab, usually after a blank line. Fenced blocks are clearer for multiple lines. A fence can be labeled with a language for syntax highlighting.

~~~markdown
This is a normal paragraph:

    This is a code block.

End of the block.
~~~

For fenced code, begin and end with three backticks or tildes. HTML <pre> and <code> are alternatives when the renderer allows raw HTML. The following Java and C++ examples are also actual demonstrations of syntax-highlighted blocks.

~~~java
public class BootSpringBootApplication {
    public static void main(String[] args) {
        System.out.println("Hello, Honeymon");
    }
}
~~~

~~~cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <iterator>

int main() {
    std::vector<int> numbers = {5, 2, 8, 1, 9, 4};
    std::sort(numbers.begin(), numbers.end());
    for (int num : numbers) {
        std::cout << num << " ";
    }
    std::cout << "\n";
    auto it = std::find(numbers.begin(), numbers.end(), 8);
    if (it != numbers.end()) {
        std::cout << "Found 8 at index: "
                  << std::distance(numbers.begin(), it) << "\n";
    }
}
~~~

The expected output is 1 2 4 5 8 9 and Found 8 at index: 4. To show the literal Markdown fence inside another code block, use a longer fence or the alternative delimiter. [GitHub syntax highlighting guide](https://docs.github.com/en/github/writing-on-github/creating-and-highlighting-code-blocks#syntax-highlighting).

## Horizontal rules
Three or more -, * or _ on a line (with optional spaces) make a thematic break. Leave a blank line after text so --- is not interpreted as an H2 underline.

~~~markdown
* * *
***
- - -
---
___
~~~

## Links
~~~markdown
[Google](https://google.com "Optional title")
[Link text][id]
[id]: https://example.com "Optional title"
<https://example.com/>
<address@example.com>
~~~

The title in an inline link is separated by a space, not a comma.

## Emphasis
~~~markdown
*italic*
_italic_
**bold**
__bold__
~~strikethrough~~
~~~

Strikethrough is a common extension. Use meaningful emphasis, and take care with punctuation and spacing around markup.

## Images
~~~markdown
![Descriptive alt text](/path/to/img.jpg)
![Descriptive alt text](/path/to/img.jpg "Optional title")
~~~

Markdown does not define universal image sizing. When HTML is permitted you may use:

~~~html
<img src="/path/to/img.jpg" width="450" height="300"
     title="Example image" alt="Rubber duck">
<img src="/path/to/img.jpg" style="width:40%;height:auto"
     alt="Rubber duck">
~~~

Use real alt text, preserve aspect ratio, and check mobile layouts.

## Line breaks
A blank line separates paragraphs. Two or more trailing spaces or a terminal backslash create a hard break under CommonMark; some platforms use different defaults. Avoid relying on invisible whitespace when collaborating.

~~~markdown
First line\
Second line

New paragraph.
~~~

See [Markdown Guide](https://www.markdownguide.org/). Preview the result in your actual renderer and check code blocks, images and links before publishing.
