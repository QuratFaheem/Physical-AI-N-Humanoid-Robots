# Data Model: Physical AI and Humanoid Robots — Embodied Intelligence in the Physical World

## Overview
This document outlines the key data models for the Physical AI and Humanoid Robots project, including entities for the book content, RAG system, and simulation components.

## Book Content Data Model

### BookPart
- **id**: String (unique identifier)
- **title**: String (title of the book part)
- **description**: String (brief description)
- **order**: Integer (sequence in the book)
- **chapters**: Array of Chapter references

### Chapter
- **id**: String (unique identifier)
- **partId**: String (reference to BookPart)
- **title**: String (title of the chapter)
- **content**: String (Markdown content of the chapter)
- **order**: Integer (sequence within the part)
- **sections**: Array of Section references

### Section
- **id**: String (unique identifier)
- **chapterId**: String (reference to Chapter)
- **title**: String (title of the section)
- **content**: String (Markdown content of the section)
- **order**: Integer (sequence within the chapter)
- **codeExamples**: Array of CodeExample references

### CodeExample
- **id**: String (unique identifier)
- **sectionId**: String (reference to Section)
- **title**: String (title/description of the example)
- **language**: String (programming language)
- **code**: String (the actual code)
- **explanation**: String (explanation of what the code does)

## RAG System Data Model

### Document
- **id**: String (unique identifier)
- **title**: String (title of the document)
- **content**: String (full text content)
- **source**: String (source file or URL)
- **embedding**: Array of Float (vector representation of content)
- **metadata**: Object (additional metadata like page number, section)
- **createdAt**: DateTime (when the document was indexed)
- **updatedAt**: DateTime (when the document was last updated)

### ChatSession
- **id**: String (unique identifier)
- **userId**: String (user identifier, if available)
- **createdAt**: DateTime (when the session started)
- **updatedAt**: DateTime (when the session was last updated)
- **messages**: Array of Message references
- **isActive**: Boolean (whether the session is currently active)

### Message
- **id**: String (unique identifier)
- **sessionId**: String (reference to ChatSession)
- **role**: String (either 'user' or 'assistant')
- **content**: String (the message content)
- **timestamp**: DateTime (when the message was created)
- **context**: Object (additional context like selected text, source documents)

### ChatConfig
- **id**: String (unique identifier)
- **sessionId**: String (reference to ChatSession)
- **useSelectedTextOnly**: Boolean (whether to use only selected text as context)
- **selectedText**: String (text selected by user, if applicable)
- **temperature**: Float (LLM temperature parameter)
- **maxTokens**: Integer (maximum tokens for response)

## Simulation Data Model

### RobotModel
- **id**: String (unique identifier)
- **name**: String (name of the robot model)
- **urdfPath**: String (path to URDF file)
- **description**: String (brief description)
- **joints**: Array of Joint references
- **links**: Array of Link references

### Joint
- **id**: String (unique identifier)
- **robotId**: String (reference to RobotModel)
- **name**: String (name of the joint)
- **type**: String (revolute, prismatic, fixed, etc.)
- **parentLink**: String (name of parent link)
- **childLink**: String (name of child link)
- **limits**: Object (min/max values for joint movement)

### Link
- **id**: String (unique identifier)
- **robotId**: String (reference to RobotModel)
- **name**: String (name of the link)
- **inertial**: Object (mass, center of mass, inertia matrix)
- **visual**: Object (visual properties like mesh, color)
- **collision**: Object (collision properties like mesh)

### SimulationEnvironment
- **id**: String (unique identifier)
- **name**: String (name of the environment)
- **worldFile**: String (path to Gazebo world file)
- **description**: String (brief description)
- **robots**: Array of RobotPlacement references
- **objects**: Array of StaticObject references

### RobotPlacement
- **id**: String (unique identifier)
- **environmentId**: String (reference to SimulationEnvironment)
- **robotId**: String (reference to RobotModel)
- **position**: Object (x, y, z coordinates)
- **orientation**: Object (quaternion or Euler angles)
- **initialJoints**: Object (initial joint positions)

### StaticObject
- **id**: String (unique identifier)
- **environmentId**: String (reference to SimulationEnvironment)
- **name**: String (name of the object)
- **modelType**: String (type of model - box, cylinder, etc.)
- **position**: Object (x, y, z coordinates)
- **scale**: Object (x, y, z scale)
- **properties**: Object (physical properties like friction)

## State Transitions

### ChatSession States
- `active` → A new session is created when a user starts chatting
- `active` → `inactive` → Session times out after 30 minutes of inactivity
- `inactive` → `archived` → Session is explicitly closed by the system after a period

### Document States
- `pending` → Document is ready to be processed
- `pending` → `processing` → Embedding is being generated
- `processing` → `indexed` → Document is available for RAG queries
- `indexed` → `updated` → Content has changed and needs re-indexing
- `updated` → `processing` → Embedding is being regenerated

## Validation Rules

### Book Content Validation
- Each BookPart must have a unique title and order value
- Chapters must belong to a valid BookPart
- Section content cannot exceed 10,000 characters
- Code examples must be associated with a valid section

### RAG System Validation
- Document content cannot exceed 50,000 characters
- Chat sessions cannot have more than 100 messages without being archived
- Message content cannot exceed 5,000 characters
- User IDs must be validated against an authentication system

### Simulation Validation
- Robot joints must have valid parent-child relationships
- Robot models must have at least one fixed joint to ground
- Simulation environments cannot have overlapping robot placements
- Object positions must be within environment bounds