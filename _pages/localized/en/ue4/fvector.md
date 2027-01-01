---
layout: single
lang: en
locale: en-US
title: "Unreal Engine FVector: vector arithmetic, directions and safe normalization"
excerpt: "Understand position, displacement, magnitude, dot/cross products and normalized movement directions in UE4."
description: "Understand position, displacement, magnitude, dot/cross products and normalized movement directions in UE4."
permalink: /en/ue4/fvector/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-13
last_modified_at: 2027-01-01
---

## Overview
FVector represents three spatial components X, Y and Z. A vector may represent a point relative to an origin, a displacement, direction, velocity, acceleration or force depending on context. In UE4 FVector generally uses float components; UE5's Large World Coordinates introduced double-precision aliases, so consult the engine version for exact types.

FVector(1, 0, 0) has length 1 and points along positive X. Unreal uses a Z-up, left-handed coordinate convention for world orientation.

## Arithmetic
- Addition: (1,2,3) + (4,5,6) = (5,7,9).
- Subtraction: (4,5,6) − (1,2,3) = (3,3,3), displacement from the second point to the first.
- Scalar multiplication: 2 × (1,2,3) = (2,4,6), preserving direction for a positive scalar.
- Magnitude: sqrt(X² + Y² + Z²), calculated with Size(). Use SizeSquared() when only comparing distances to avoid a square root.
- Dot product: A·B = |A||B|cos θ. Useful for facing tests; for normalized vectors, the result ranges from −1 to 1.
- Cross product: FVector::CrossProduct(A,B) gives a perpendicular vector with direction determined by operand order.
- Normalization: divide by length to produce a unit vector, handling near-zero lengths.

## Code example
~~~cpp
FVector Location(100.0f, 200.0f, 300.0f);
float Size = Location.Size();  // About 374.166 in UE4
FVector Direction = Location.GetSafeNormal();

FVector A(1.0f, 0.0f, 0.0f);
FVector B(0.0f, 1.0f, 0.0f);
FVector C = A + B;             // (1, 1, 0)
float Dot = FVector::DotProduct(A, B); // 0
FVector Cross = FVector::CrossProduct(A, B); // (0, 0, 1)
~~~

Normalize() modifies its vector in place and reports whether normalization succeeded. GetSafeNormal() returns a safely normalized copy, with a zero fallback for tiny vectors by default. Do not normalize a location in place if you need the original position.

## Use cases
- Location: spatial object coordinates.
- Direction: movement and orientation.
- Velocity/acceleration: physical movement state.
- Force: applied force direction and magnitude.
- Collision: distance comparisons and geometric queries.

For example:

~~~cpp
const FVector ToTarget = TargetLocation - GetActorLocation();
const FVector MoveDirection = ToTarget.GetSafeNormal();
const float Facing = FVector::DotProduct(
    GetActorForwardVector(), MoveDirection);
~~~

When MoveDirection is nonzero and both directions are normalized, Facing greater than zero means the target lies broadly in front; it does not by itself imply line of sight. Use a raycast/trace for obstruction checks.

For range checks compare ToTarget.SizeSquared() to Range * Range. Distinguish world and local coordinates, and be explicit about units (Unreal's default distance unit is centimeters). These habits prevent direction/position and performance bugs.
