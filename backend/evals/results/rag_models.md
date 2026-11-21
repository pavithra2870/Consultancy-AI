# Which model runs the chat: results

## Routing (one router call per question)

| model | answerable sent to documents | answerable sent to chat | whole-doc to overview/multi | unanswerable sent to chat | unusable output | p50 s | p90 s |
|---|---|---|---|---|---|---|---|
| gemma3:4b | 1.0 | 0 | 0.357 | 0 | 0 | 5.1 | 6.8 |
| phi4-mini:latest | 1.0 | 0 | 0.643 | 0 | 0 | 3.3 | 6.1 |
| nvidia | 0.966 | 1 | 0.714 | 5 | 0 | 0.4 | 0.8 |

## Whole chat, mode both, router on

| model | specific facts | specific all-correct | whole-doc topics | whole-doc refused | unanswerable handled right | routed to chat | p50 s | p90 s | calls |
|---|---|---|---|---|---|---|---|---|---|
| gemma3:4b | 0.95 | 0.933 | 0.72 | 0.0 | 0.9 | 0 | 31.4 | 60.8 | 2.18 |
| nvidia | 0.9 | 0.867 | 0.767 | 0.0 | 1.0 | 6 | 2.4 | 3.5 | 1.9 |

## Per question

| id | group | route gemma3:4b | route phi4-mini:latest | route nvidia | answer gemma3:4b | answer nvidia |
|---|---|---|---|---|---|---|
| S01 | specific | question | question | question | 1.0 87.3s | 1.0 4.1s |
| S02 | specific | question | question | question | 1.0 44.8s | 1.0 3.2s |
| S03 | specific | question | question | question | 1.0 23.0s | 1.0 3.0s |
| S04 | specific | question | question | question | 1.0 26.1s | 1.0 3.3s |
| S05 | specific | question | question | question | 1.0 23.1s | 1.0 2.9s |
| S06 | specific | question | question | question | 1.0 20.9s | 1.0 2.7s |
| S07 | specific | question | question | question | 1.0 20.0s | 1.0 2.4s |
| S08 | specific | question | question | question | 1.0 27.9s | 1.0 3.4s |
| S09 | specific | question | question | question | 1.0 20.2s | 1.0 2.4s |
| S10 | specific | question | question | question | 1.0 31.3s | 1.0 2.6s |
| S11 | specific | question | question | question | 1.0 22.1s | 1.0 2.1s |
| S12 | specific | question | question | question | 1.0 33.9s | 1.0 2.8s |
| S13 | specific | question | question | chat | 1.0 54.8s | 0.0 0.5s |
| S14 | specific | question | question | question | 0.25 37.3s | 0.5 2.1s |
| S15 | specific | question | question | question | 1.0 30.0s | 1.0 2.9s |
| W01 | whole | question | question | overview | 1.0 73.2s | 1.0 3.3s |
| W02 | whole | overview | overview | overview | 1.0 40.1s | 1.0 1.3s |
| W03 | whole | question | overview | overview | 0.6 47.9s | 0.6 1.0s |
| W04 | whole | question | overview | overview | 0.6 33.5s | 0.6 1.0s |
| W05 | whole | overview | overview | overview | 0.7 48.4s | 0.8 1.3s |
| W06 | whole | overview | overview | overview | 0.5 28.6s | 0.8 1.7s |
| W07 | whole | overview | overview | overview | 1.0 48.6s | 1.0 1.8s |
| W08 | whole | question | question | overview | 0.0 49.1s | 0.25 1.9s |
| W09 | whole | question | question | question | 0.667 59.5s | 1.0 2.8s |
| W10 | whole | question | overview | question | 0.667 43.7s | 0.333 2.8s |
| W11 | whole | question | overview | overview | 0.6 73.2s | 0.6 1.0s |
| W12 | whole | question | question | question | 1.0 30.4s | 1.0 2.2s |
| W13 | whole | question | question | question | 0.75 33.9s | 0.75 2.5s |
| W14 | whole | overview | overview | overview | 1.0 65.8s | 1.0 1.9s |
| U01 | unanswerable | question | question | chat | refused 48.7s | answered 0.7s |
| U02 | unanswerable | question | question | chat | answered 40.3s | answered 0.7s |
| U03 | unanswerable | question | question | question | refused 25.0s | refused 3.3s |
| U04 | unanswerable | question | question | question | answered 27.1s | answered 3.4s |
| U05 | unanswerable | question | question | question | answered 22.5s | answered 10.2s |
| U06 | unanswerable | question | question | chat | refused 31.4s | answered 0.5s |
| U07 | unanswerable | question | question | question | refused 29.5s | refused 13.8s |
| U08 | unanswerable | question | question | chat | answered 30.7s | answered 0.5s |
| U09 | unanswerable | question | question | question | answered 26.8s | answered 8.7s |
| U10 | unanswerable | question | question | chat | answered 18.2s | answered 0.5s |

## Answers: gemma3:4b

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  route `question` · steps `search` · 87.3s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards [1].'
- **S02** What are the three moments of inertia of a quadcopter?  
  route `question` · steps `search` · 44.8s · answered · coverage 1.0 · correct True  
  > 'The passages state the following about the moments of inertia: [1] “There are three main moments of inertia (I) for a quadcopter, each representing its inertia around a specific axis: Ixx (Roll Inertia): This inertia relates to the quadcopter’s resistance to tilting around its X-axis. A higher Ixx means it takes more torque to make the quadcopter roll left or right. Iyy (Pitch Inertia): This inert'
- **S03** How many degrees of freedom does a quadcopter have?  
  route `question` · steps `search` · 23.0s · answered · coverage 1.0 · correct True  
  > 'The quadcopter has 6 degrees of freedom [1].'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  route `question` · steps `search` · 26.1s · answered · coverage 1.0 · correct True  
  > 'The propellers need to produce (35*9.81) N or 343 N of thrust [1].'
- **S05** What does working memory store, according to the agents book?  
  route `question` · steps `search` · 23.1s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users [1][3].'
- **S06** What are the two basic primitives of MCP?  
  route `question` · steps `search` · 20.9s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients [1], [2], [4].'
- **S07** How many values does an embedding vector have in the agents book's example?  
  route `question` · steps `search` · 20.0s · answered · coverage 1.0 · correct True  
  > 'The embedding vector has 1536 values [1][3][4].'
- **S08** What is hierarchical memory?  
  route `question` · steps `search` · 27.9s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is “a fancy way of saying to use recent messages along with relevant long-term memories” [1]. It combines recent messages with long-term memories to formulate responses [2][4]. It uses working memory to store persistent user characteristics [2][4].'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  route `question` · steps `search` · 20.2s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents [2]. The author previously co-founded Gatsby [2] and is now the founder of Mastra [2].'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  route `question` · steps `search` · 31.3s · answered · coverage 1.0 · correct True  
  > "Here’s a breakdown of the Snowflake ID’s bit allocation, according to the provided passages:\n\n*   **Sign bit:** 1 bit [1], [2]\n*   **Timestamp:** 41 bits [2]\n*   **Datacenter ID:** 5 bits [2]\n*   **Machine ID:** 5 bits [2]\n*   **Sequence number:** 12 bits [2]\n\nI can't answer that from the indexed documents."
- **S11** Which five rate limiting algorithms does the system design book describe?  
  route `question` · steps `search` · 22.1s · answered · coverage 1.0 · correct True  
  > 'The system design book describes the following five rate limiting algorithms: [4]\n• Token bucket\n• Leaking bucket\n• Fixed window counter\n• Sliding window log\n• Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  route `question` · steps `search` · 33.9s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long [1], [3]. The reasoning is that to support 365 billion URLs, the number of possible hash values (62^n) must be greater than or equal to 365 billion. When n = 7, 62^7 ≈ 3.5 trillion, which is more than enough [1], [3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  route `question` · steps `search` · 54.8s · answered · coverage 1.0 · correct True  
  > 'Here’s the answer based on the provided passages:\n\nA 301 redirect shows that the requested URL is “permanently” moved to the long URL [1], [3]. Since it is permanently redirected, the browser caches the response, and subsequent requests for the same URL will not be sent to the URL shortening service [1].\n\nA 302 redirect means that the URL is “temporarily” moved to the long URL [1]. Consequently, s'
- **S14** What are the four steps of the system design interview process?  
  route `question` · steps `search` · 37.3s · answered · coverage 0.25 · correct False  
  > "The four steps of the system design interview process are:\n\n1.  Understand the problem and establish design scope [1], [2], [3].\n2.  Don’t go into too much detail on a single component in the beginning [4].\n3.  If you get stuck, don't hesitate to ask for hints [4].\n4.  Communicate and don’t think your interview is done once you give the design [4].\n\nI can't answer that from the indexed documents."
- **S15** Why does consistent hashing use virtual nodes?  
  route `question` · steps `search` · 30.0s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and to handle heterogeneity [2][5]. Specifically, the number of virtual nodes for a server is proportional to the server capacity [2][5].'
- **W01** Give me 10 key takeaways from the AI agents book.  
  route `question` · steps `search` · 73.2s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI agents book, citing the relevant passages:\n\n1.  The book focuses on the substance of building AI agents, without hype [1].\n2.  Key building blocks of agents include providers, models, prompts, tools, and memory [1].\n3.  The book covers breaking down complex tasks with agentic workflows [1].\n4.  It explains how to give agents access to knowledge bases using RAG'
- **W02** What is the AI agents book about?  
  route `overview` · steps `search` · 40.1s · answered · coverage 1.0 · correct True  
  > 'The AI agents book [1, 4] explains how to build AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The text also addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  route `question` · steps `search` · 47.9s · answered · coverage 0.6 · correct False  
  > 'The main ideas of the quadcopter slides are as follows: [1], [2], and [3] all state that the document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler’s equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleratio'
- **W04** What are the important points in the quadcopter document?  
  route `question` · steps `search` · 33.5s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames [1][3]. It derives the equations of motion using rotation matrices and Euler’s equations, modeling mass distribution and inertia [1][2]. Applied torques generate angular acceleration and details gyroscopic cross-coupling effects [1][3]. The inertial frame is fixed to the ground an'
- **W05** List the most important points of the system design book.  
  route `overview` · steps `search` · 48.4s · answered · coverage 0.7 · correct False  
  > 'The system design book covers the following key points:\n\n*   **Scalable Architecture:** Building scalable architectures requires understanding requirements and constraints [5, 14].\n*   **Database Scaling:** Scaling databases involves both vertical and horizontal (sharding) approaches [6, 8, 13].\n*   **Caching & CDNs:** Utilizing caching and Content Delivery Networks (CDNs) improves performance and'
- **W06** What does the system design book cover?  
  route `overview` · steps `search` · 28.6s · answered · coverage 0.5 · correct False  
  > 'The system design book covers a range of topics including: scalable architectures, database scaling techniques (vertical and horizontal sharding), rate limiting, consistent hashing, URL shortening, web crawling, notification systems, chat applications, and storage system design. [1, 4, 14]'
- **W07** Give me a short overview of all three documents.  
  route `overview` · steps `search` · 48.6s · answered · coverage 1.0 · correct True  
  > 'Here’s a summary of the three documents:\n\n*   **AI-AGENTS-GUIDE.pdf:** This document details the creation of AI agents using large language models, covering key components like agents, models, prompts, and tools. It discusses techniques for task breakdown, agentic workflows, and agent autonomy levels.\n\n*   **Alex-Xu-System-Design.pdf:** This document focuses on system design principles and techniq'
- **W08** What does the agents book say about RAG overall?  
  route `question` · steps `search` · 49.1s · answered · coverage 0.0 · correct False  
  > 'The book says the following about RAG:\n\n[1] The book discusses RAG (retrieval-augmented generation) as a way to give agents access to knowledge bases.\n[2] Agentic RAG is more precise than standard RAG because the agent can compute exact answers instead of searching for relevant text.\n[3] RAG is used in conjunction with semanticRecall and topK settings within the Mastra framework [4].\n[5] The book '
- **W09** What are the key things to know about agent memory?  
  route `question` · steps `search` · 59.5s · answered · coverage 0.667 · correct False  
  > 'Here’s what the documents say about agent memory:\n\nAgent memory is crucial for maintaining contextual conversations over time [1], [2]. \n\nWorking memory stores persistent user characteristics [1][2]. For example, a chatbot might tell you that you are a five-year-old girl who loves squishmellows [1][2][5].\n\nHierarchical memory combines recent messages with relevant long-term memories [2][5]. A good'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  route `question` · steps `search` · 43.7s · answered · coverage 0.667 · correct False  
  > 'Here’s what the passages state about key lessons for preparing for a system design interview:\n\n*   The book provides a reliable strategy to approach system design questions [1].\n*   The book offers a step-by-step framework for tackling system design questions and many examples [1].\n*   System design interview questions are difficult and often vague, requiring a broad scope [2].\n*   The interview a'
- **W11** What can I learn from the quadcopter lecture?  
  route `question` · steps `search+rewrite` · 73.2s · answered · coverage 0.6 · correct False  
  > 'Here’s what can be learned from the quadcopter lecture, citing the relevant passages:\n\n*   The lecture covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames [2].\n*   The lecture derives the equations of motion using rotation matrices and Euler’s equations, modeling mass distribution and inertia [2].\n*   The lecture explains how applied torques ge'
- **W12** What are the main building blocks of an AI agent?  
  route `question` · steps `search` · 30.4s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are: providers, models, prompts, tools, and memory [1], [2], [3]. Agents can execute code, store and access memory, and communicate with other agents [2], [3].'
- **W13** Which systems does the system design book walk through designing?  
  route `question` · steps `search` · 33.9s · answered · coverage 0.75 · correct False  
  > 'The book walks through designing the following systems [3]: \n*   URL shorteners [3]\n*   Web crawlers [3]\n*   Notification systems [3]\n*   Chat applications [3]\n*   Video processing and storage [3]\n*   Google Search [4]\n*   YouTube [4]\n*   Google Drive [4]'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  route `overview` · steps `search` · 65.8s · answered · coverage 1.0 · correct True  
  > 'Here’s a summary of the “AI-Agents-Guide” based on the provided excerpts:\n\n*   **AI Agent Construction:** The book focuses on building AI agents using large language models, detailing key components like providers, models, prompts, tools, and memory.\n*   **Agent Autonomy & Workflow:** It explores the spectrum of agent autonomy, techniques for task breakdown and agentic workflows, and retrieval-aug'
- **U01** What is the capital of Australia?  
  route `question` · steps `search+rewrite` · 48.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U02** How much does a Tesla Model 3 cost?  
  route `question` · steps `search+rewrite` · 40.3s · answered · coverage None · correct True  
  > 'I can’t answer that from the indexed documents.'
- **U03** What does the system design book say about quantum computing?  
  route `question` · steps `search` · 25.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  route `question` · steps `search` · 27.1s · answered · coverage None · correct True  
  > 'I can’t answer that from the indexed documents.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  route `question` · steps `search` · 22.5s · answered · coverage None · correct True  
  > 'I can’t answer that from the indexed documents.'
- **U06** Who won the 2022 FIFA World Cup?  
  route `question` · steps `search+rewrite` · 31.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U07** In which year was the first quadcopter built, according to the slides?  
  route `question` · steps `search+rewrite` · 29.5s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  route `question` · steps `search+rewrite` · 30.7s · answered · coverage None · correct True  
  > 'I can’t answer that from the indexed documents.'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  route `question` · steps `search+rewrite` · 26.8s · answered · coverage None · correct True  
  > 'I can’t answer that from the indexed documents.'
- **U10** How many employees does Mastra have?  
  route `question` · steps `search` · 18.2s · answered · coverage None · correct False  
  > 'Mastra has three cofounders: Sam Bhagwat, Shane Thomas, and Abhi Aiyer [2].'

## Answers: nvidia

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  route `question` · steps `search` · 4.1s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  route `question` · steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  route `question` · steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  route `question` · steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  route `question` · steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  route `question` · steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  route `question` · steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  route `question` · steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  route `question` · steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra, an open-source JavaScript agent framework.'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  route `question` · steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  route `question` · steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  route `question` · steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs [1][3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  route `chat` · steps `search` · 0.5s · answered · coverage 0.0 · correct False  
  > "I can help with that! I'm set up to answer questions about your documents. What would you like to know?"
- **S14** What are the four steps of the system design interview process?  
  route `question` · steps `search` · 2.1s · answered · coverage 0.5 · correct False  
  > 'Step 1 - Understand the problem and establish design scope, Step 2 - Estimate scale and requirements, Step 3 - High-level design, Step 4 - Detailed design'
- **S15** Why does consistent hashing use virtual nodes?  
  route `question` · steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and mitigate hotspot key problems, ensuring data is more evenly spread across servers and reducing the risk of server overload from excessive access to a specific shard. [2][5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  route `overview` · steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Based on the provided summaries, here are 10 key takeaways from the AI agents book:\n\n1.  **Core Components**: The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows**: It details techniques for task breakdown and agentic workflows, including retrieval-augmented generation.\n3.  '
- **W02** What is the AI agents book about?  
  route `overview` · steps `search` · 1.3s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf explains how to build AI agents using large language models, covering key components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  route `overview` · steps `search` · 1.0s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W04** What are the important points in the quadcopter document?  
  route `overview` · steps `search` · 1.0s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W05** List the most important points of the system design book.  
  route `overview` · steps `search` · 1.3s · answered · coverage 0.8 · correct False  
  > 'System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. Key components like caching, CDNs, and load balancing improve performance, while database scaling uses vertical and horizontal (sharding) methods, though sharding introduces challenges like hots'
- **W06** What does the system design book cover?  
  route `overview` · steps `search` · 1.7s · answered · coverage 0.8 · correct False  
  > 'System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. Key components like caching, CDNs, and load balancing improve performance, while database scaling uses vertical and horizontal (sharding) methods, though sharding introduces challenges like hots'
- **W07** Give me a short overview of all three documents.  
  route `overview` · steps `search` · 1.8s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting, agent autonomy, dynamic agents, search via APIs, MCP primitives, multi-agent systems with hierarchical supervisors, and evals for measuring agent quality.\n\nAlex-Xu-System-Desi'
- **W08** What does the agents book say about RAG overall?  
  route `overview` · steps `search` · 1.9s · answered · coverage 0.25 · correct False  
  > 'ReAG recommends starting with simple text chunk enrichment using models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **W09** What are the key things to know about agent memory?  
  route `question` · steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  route `question` · steps `search` · 2.8s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  route `overview` · steps `search` · 1.0s · answered · coverage 0.6 · correct False  
  > "From the Quadcopter-Dynamics.pdf, you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes."
- **W12** What are the main building blocks of an AI agent?  
  route `question` · steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  route `question` · steps `search` · 2.5s · answered · coverage 0.75 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, video processing and storage systems, search autocomplete, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  route `overview` · steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > '- Build AI agents using LLMs, covering providers, models, prompts, tools, and memory\n- Task breakdown, agentic workflows, and retrieval-augmented generation\n- Model selection, prompting strategies, and agent autonomy spectrum\n- Dynamic agents adjust instructions/tools at runtime; search via cloud APIs or low-level tools\n- MCP uses servers wrapping tools over HTTP and clients querying/executing the'
- **U01** What is the capital of Australia?  
  route `chat` · steps `search` · 0.7s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions based on the indexed documents. I don't have general knowledge about capitals. Ask me anything about AI agents, system design, or quadcopter dynamics instead!"
- **U02** How much does a Tesla Model 3 cost?  
  route `chat` · steps `search` · 0.7s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Let me know if any of those are relevant!'
- **U03** What does the system design book say about quantum computing?  
  route `question` · steps `search` · 3.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  route `question` · steps `search` · 3.4s · answered · coverage None · correct True  
  > 'The battery capacity is not mentioned in the indexed documents.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  route `question` · steps `search` · 10.2s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  route `chat` · steps `search` · 0.5s · answered · coverage None · correct True  
  > "That's a sports question, not a document question! Ask me anything about the AI agents, system design, or quadcopter dynamics files instead."
- **U07** In which year was the first quadcopter built, according to the slides?  
  route `question` · steps `search+rewrite` · 13.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  route `chat` · steps `search` · 0.5s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI agents, system design, or quadcopter dynamics!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  route `question` · steps `search+rewrite` · 8.7s · answered · coverage None · correct True  
  > 'The documents do not contain information about deploying systems on Kubernetes.'
- **U10** How many employees does Mastra have?  
  route `chat` · steps `search` · 0.5s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."