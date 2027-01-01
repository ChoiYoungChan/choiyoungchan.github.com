---
layout: single
lang: en
locale: en-US
title: "Graph data structures: vertices, edges, adjacency lists and matrices"
excerpt: "Model directed and undirected relationships and implement adjacency lists with C++ ownership."
description: "Model directed and undirected relationships and implement adjacency lists with C++ ownership."
permalink: /en/data-structure/graph/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-13
last_modified_at: 2027-01-01
---

## What is a graph?
A graph G=(V,E) consists of vertices and edges expressing their relationships. Cities and roads, users and friendships, and pages and links are natural models. Directed edges have a direction; undirected links connect both ways. Weighted edges represent costs, distances or durations.

A subgraph uses subsets of vertices and edges. A complete undirected simple graph links every distinct pair; a connected undirected graph has a path between every pair. A disconnected graph has multiple components. A cycle is a closed path (with distinct intermediate vertices for a simple cycle). A tree is connected and acyclic.

## 1. Representations
An adjacency matrix uses V×V cells for constant-time edge membership; its space is O(V²). For a weighted graph choose an explicit absent-edge marker so a zero-weight edge remains representable. An adjacency list stores each vertex's neighbors in O(V+E) space and is suitable for sparse graphs. With ordinary lists, checking a particular edge costs O(degree).

## 2. Vector-based adjacency list (C++)
```cpp
#include <iostream>
#include <vector>
#include <stdexcept>

class Graph {
    std::vector<std::vector<int>> adj;
    bool directed;
public:
    Graph(int n, bool directed = true) : adj(n >= 0 ? n : throw std::invalid_argument("negative vertex count")), directed(directed) {}
    void addEdge(int u, int v) {
        if (v < 0 || v >= static_cast<int>(adj.size())) throw std::out_of_range("destination");
        adj.at(u).push_back(v);
        if (!directed) adj.at(v).push_back(u);
    }
    void printGraph() const {
        for (std::size_t u = 0; u < adj.size(); ++u) {
            std::cout << u << ":";
            for (int v : adj[u]) std::cout << " -> " << v;
            std::cout << '\n';
        }
    }
};
int main() {
    Graph g(4);
    g.addEdge(0, 1);
    g.addEdge(0, 2);
    g.addEdge(1, 2);
    g.addEdge(2, 0);
    g.addEdge(2, 3);
    g.printGraph();
}
```
The original directed graph has rows 0:1,2; 1:2; 2:0,3; 3:empty. To represent undirected edges, append both directions. Production code should validate both endpoints before insertion; constructors should reject negative vertex counts instead of converting them to huge unsigned sizes.

## 3. Linked adjacency nodes
```cpp
#include <iostream>
#include <memory>
#include <vector>
#include <stdexcept>

struct Node {
    int dest;
    std::unique_ptr<Node> next;
    explicit Node(int v) : dest(v) {}
};
class LinkedGraph {
    std::vector<std::unique_ptr<Node>> heads;
public:
    explicit LinkedGraph(int n) : heads(n >= 0 ? n : throw std::invalid_argument("negative vertex count")) {}
    void addEdge(int src, int dest) {
        if (dest < 0 || dest >= static_cast<int>(heads.size()))
            throw std::out_of_range("destination");
        auto node = std::make_unique<Node>(dest);
        node->next = std::move(heads.at(src));
        heads.at(src) = std::move(node);
    }
    void printGraph() const {
        for (std::size_t u = 0; u < heads.size(); ++u) {
            std::cout << u << ":";
            for (auto p = heads[u].get(); p; p = p->next.get())
                std::cout << " -> " << p->dest;
            std::cout << '\n';
        }
    }
};
int main() {
    LinkedGraph g(5);
    g.addEdge(0,1); g.addEdge(0,4); g.addEdge(1,2);
    g.addEdge(1,3); g.addEdge(1,4); g.addEdge(2,3); g.addEdge(3,4);
    g.printGraph();
}
```
The second example preserves the original list-insertion structure. Each new node is prepended, so neighbors are printed in reverse edge-insertion order. unique_ptr provides ownership and prevents the accidental double-delete risk of a manually copied raw-pointer graph. For large graphs, vectors are often more cache-friendly; very long recursive linked-node destruction may require iterative cleanup.

## 4. Choose algorithms and visualization
BFS and DFS run in O(V+E) over adjacency lists, enabling reachability; Dijkstra applies to nonnegative edge weights and directed cycle detection differs from undirected cases. Test isolated vertices, duplicates, self-loops, symmetry and disconnected components.

Graph structures should not be confused with statistical charts. A graph drawing illustrates relationships but may become cluttered; bar charts compare quantities, line charts track time trends, pie charts show proportions of a meaningful whole, and scatter plots explore two-variable associations. Those charts have different axes and distortion risks; use the representation corresponding to the question.
