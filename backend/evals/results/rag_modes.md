# RAG modes: results

Model: nvidia · questions: 48 · documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, Quadcopter-Dynamics.pdf

| mode | router | specific facts | specific all-correct | whole-doc topics | topic questions | named-document answers clean | whole-doc refused | unanswerable refused | p50 s | p90 s | whole p50 s | calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | on | 0.967 | 0.933 | 0.574 | 0.917 | 1.0 | 0.0 | 1.0 | 2.4 | 5.7 | 1.9 | 1.85 |
| ladder | on | 0.967 | 0.933 | 0.466 | 0.917 | 1.0 | 0.0 | 1.0 | 2.5 | 5.1 | 1.8 | 1.96 |
| summaries | on | 0.967 | 0.933 | 0.73 | 0.917 | 1.0 | 0.0 | 1.0 | 2.8 | 5.7 | 1.9 | 1.85 |
| both | on | 0.983 | 0.933 | 0.755 | 0.917 | 1.0 | 0.0 | 1.0 | 2.7 | 6.3 | 1.8 | 1.94 |

## Documents and summary cost

| file | words | chunks | summaries | extract s | index s | summary s |
|---|---|---|---|---|---|---|
| AI-AGENTS-GUIDE.pdf | 12587 | 141 | 28 | 58.1 | 56.7 | 32.2 |
| Alex-Xu-System-Design.pdf | 46142 | 520 | 99 | 18.2 | 42.4 | 59.4 |
| Quadcopter-Dynamics.pdf | 2015 | 26 | 7 | 57.2 | 2.3 | 3.8 |

## Answers: baseline|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search+topic` · 32.7s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground).'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 8.3s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 4.4s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 1.8s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > "The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, making it sufficient to support the system's scale. [3]"
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first. [1][3] If the priority is to reduce server load, 301 redirect is preferable as only the first request of the same URL is sent to the'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 1.9s · answered · coverage 0.5 · correct False  
  > 'The four steps are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - Design core components, Step 4 - Detailed design and trade-offs.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, particularly to mitigate the problem of hotspot keys where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.7s · answered · coverage 0.286 · correct False  
  > "Here are 10 key takeaways from the AI agents guide:\n\n1.  **Frontier Tech Focus:** Understanding frontier tech is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **Prompt Engineering:** AI models can be sensitive to formatting; using capitalization for weight, XML-like structure for precision, and structured prompts (task, context, constrain"
- **W02** What is the AI agents book about?  
  steps `search` · 1.0s · answered · coverage 0.25 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, evaluation methods, security concerns, and the evolving landscape of agent development.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.2s · answered · coverage 1.0 · correct True  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include the inertial frame and axes, mass and inertia properties (moments of inertia Ixx, Iyy, Izz), rotor dynamics and thrust generation, kinematics using Euler angles (φ, θ, ψ) and angular velocity, and a simple mass distribution model with specified inertia values.'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.2s · answered · coverage 0.8 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, mass distribution, inertia properties, kinematics, and control input calculations. Key topics include axes and inertial frames, mass and inertia, moments of inertia (roll, pitch, yaw), Euler angles for orientation, angular velocity conversion, thrust and drag forces, symmetric mass distribution with principal inertia, and control s'
- **W05** List the most important points of the system design book.  
  steps `search` · 6.8s · answered · coverage 0.4 · correct False  
  > 'The book covers system design interview preparation, including rate limiting, unique ID generation, analytics tracking, notification system design, trending search support via CDNs, and general best practices for scalable system architecture.'
- **W06** What does the system design book cover?  
  steps `search` · 1.9s · answered · coverage 0.3 · correct False  
  > 'The book covers system design interview topics, including rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search query support, with examples and architectural guidance.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (Source [1] & [2]):** A guide focused on the substance of building AI agents without hype. It covers the rapid advances in LLMs enabling new agent applications and warns about the "eternal September" of new developers entering the field, constant model updates, and security vulnerabilities (like leaking privat'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 2.7s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a pattern of LLM-driven search that helps search through large corpora of proprietary information to send relevant bits to any particular LLM call, and it covers how RAG helps agents ingest user data and synthesize it with their global knowledge base to give users high quality responses.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 4.2s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs need help managing longer-term context and historical interactions. Working memory stores persistent, long-term characteristics of users, such as preferences or identity details. Hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Memory processors like `ToolCallFil'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 1.2s · answered · coverage 0.0 · correct False  
  > 'The book covers core system design topics such as rate limiting, unique ID generation, analytics tracking, notification systems, and real-time search, with emphasis on scalability, reliability, and practical design patterns for interview scenarios.'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.6s · answered · coverage 0.8 · correct False  
  > 'The quadcopter lecture covers the physics and dynamics of quadcopter flight, including its physical characteristics (axes, mass, inertia, rotors), kinematics (position and orientation using x, y, z and Euler angles φ, θ, ψ), angular velocity conversion from Euler angle rates, mass distribution and principal moments of inertia (Ixx, Iyy, Izz), and the relationship between control inputs and transla'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.8s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 4.9s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book walks through designing systems such as a rate limiter, consistent hashing, a key-value store, a unique ID generator, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.5s · answered · coverage 0.2 · correct False  
  > 'The book "Principles of Building AI Agents" by Sam Bhagwat provides a practical guide to building AI agents, covering core topics such as prompt engineering and structured inputs, data chunking and embedding with vector databases, integration with third-party services via iPaaS, evaluation methods (evals) for non-deterministic AI outputs, and security considerations in a rapidly evolving field. It'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 2.5s · answered · coverage 0.667 · correct False  
  > "The guide on RAGs covers chunking strategies, embedding providers, and how to build a RAG pipeline using Mastra's tools. [6]"
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 5.2s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing is a technique used to distribute data evenly across servers, minimizing redistribution when servers are added or removed, mitigating hotspot key problems, and enabling automatic horizontal scaling. It works by mapping servers and keys onto a hash ring, where each key is stored on the first server encountered while moving clockwise. The system addresses issues like partition siz'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 4.5s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis and is located parallel to the xy-plane at -45 degrees from the x-axis. Rotor #2 rotates negatively with respect to the body's z-axis and is located parallel to the xy-plane at -135 degrees from the x-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 4.5s · answered · coverage 1.0 · correct True  
  > 'The agents guide discusses memory as crucial for creating agents that maintain meaningful, contextual conversations over time, covering working memory, hierarchical memory, and memory processors like TokenLimiter and ToolCallFilter to manage context size and filter content.'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 19.9s · answered · coverage 0.0 · correct False  
  > 'The system design interview simulates real-life problem solving where two co-workers collaborate on an ambiguous problem and come up with a solution that meets their goals [4]. Designing a system that supports millions of users is challenging and requires continuous refinement and endless improvement [2]. In a system design interview, giving out an answer quickly without thinking gives you no bonu'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.5s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search support. It provides architectural patterns for throttling API requests via middleware, generating sortable 64-bit IDs at scale, tracking user events, equipping notification servers with authentication and retry mechanisms, and using CDNs to imp'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 3.1s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- **Prompt engineering**: Using formatting (capitalization, XML structure) and structured prompts to improve model performance.\n- **Data integration**: Connecting agents to core services (email, calendar, CRM, code repos) and using "agentic iP'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > 'The slides cover quadcopter physical characteristics (axes, mass, inertia), rotor dynamics, kinematics (position and orientation via Euler angles), angular velocity conversion, mass distribution and symmetry, and open-loop simulation with control inputs.'
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.2s · answered · coverage 0.5 · correct False  
  > 'The main topics of the AI agents book include principles of building AI agents, prompt engineering and formatting, integrations and iPaaS, data chunking and embeddings, vector databases, evals and testing, and security considerations in a rapidly evolving field.'
- **U01** What is the capital of Australia?  
  steps `search` · 2.1s · answered · coverage None · correct True  
  > "That's a general knowledge question! I can help you with topics from your documents—like AI agents, system design, or quadcopter dynamics—just ask."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 2.1s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 7.1s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 2.7s · answered · coverage None · correct True  
  > 'The passages do not contain information about battery capacity.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 3.8s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.4s · answered · coverage None · correct True  
  > "That's outside my document scope, but I'm here to help with questions about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf. What would you like to know?"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 2.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 2.0s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 2.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 1.7s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: ladder|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 5.3s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 4.3s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 4.7s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, as stated in [3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 2.2s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first. [1][3]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.2s · answered · coverage 0.5 · correct False  
  > 'The four steps are: Step 1 - Understand the problem and establish design scope; Step 2 - Propose high-level design and get buy-in; Step 3 - (not explicitly listed in the provided text, but implied as part of the 4-step process); Step 4 - (not explicitly listed in the provided text, but implied as part of the 4-step process).'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, particularly to mitigate the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.4s · answered · coverage 0.429 · correct False  
  > "Here are 10 key takeaways from the AI agents guide:\n\n1.  **Frontier Tech Focus:** Understanding frontier technology is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **Prompt Engineering:** AI models are sensitive to formatting; using capitalization, XML-like structure, and clear task/context/constraints improves instruction following (e.g"
- **W02** What is the AI agents book about?  
  steps `search` · 1.4s · answered · coverage 0.25 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, evaluation methods, security concerns, and the need for agentic iPaaS solutions. It emphasizes practical implementation without hype, focusing on frontier tech like LLMs, vector databases, and evals to measure agent quality. Topics include prompt structure, system integrations (email, calen'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include the inertial frame and axes, mass and inertia properties (moments of inertia Ixx, Iyy, Izz), rotational dynamics and Euler angles (φ, θ, ψ) for orientation, kinematics relating angular velocity to Euler angle rates, and a simple mass distribution model with specified mass and inertia values.'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.7s · answered · coverage 0.8 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, mass distribution, inertia properties, kinematics, and control input calculations. Key topics include axes and inertial frames, mass and inertia properties, moments of inertia (roll, pitch, yaw), Euler angles for orientation, angular velocity relationships, thrust and drag forces, and control subsystem inputs.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.4s · answered · coverage 0.3 · correct False  
  > 'The book covers system design interview preparation, including rate limiting, unique ID generation, analytics tracking, notification system design, real-time search support via CDNs, and retry mechanisms for reliability. It also includes author background and reader engagement notes.'
- **W06** What does the system design book cover?  
  steps `search` · 10.5s · answered · coverage 0.3 · correct False  
  > 'The book covers system design interview topics, including rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search query support, with examples and architectural guidance.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide focused on the substance of building AI agents without hype, emphasizing the need to understand frontier tech and stay humble as the field rapidly evolves and new developers enter the space.\n*   **System Design Interview: An Insider’s Guide (Alex-Xu-System-Design.pdf):** A reso'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 2.8s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a pattern of LLM-driven search that helps retrieve relevant bits from large corpora of proprietary information to send to any particular LLM call, and it covers retrieval-augmented generation as a common pattern for agents to ingest user data and synthesize it with their global knowledge base to give high-quality responses.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 4.4s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs need help managing longer-term context and historical interactions. Working memory stores persistent, long-term characteristics of users, while hierarchical memory combines recent messages with relevant long-term memories. Memory processors like `ToolCallFilter` and `TokenLimiter` help manage token usage and tool c'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 1.1s · answered · coverage 0.0 · correct False  
  > 'The book covers system design fundamentals such as rate limiting, unique ID generation, analytics, notification systems, and trending search support, with practical design patterns and interview question examples.'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.6s · answered · coverage 0.2 · correct False  
  > 'The lecture covers quadcopter physical characteristics, dynamics, mass distribution, inertia, kinematics, and control input calculation.'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 3.1s · answered · coverage 0.25 · correct False  
  > 'The system design book walks through designing a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.5s · answered · coverage 0.4 · correct False  
  > '- The guide covers principles for building AI agents, focusing on practical substance over hype.\n- It addresses prompt engineering, integration strategies, data chunking/embedding, evaluation methods, and security considerations.\n- It targets developers building agents with LLMs, offering advice on structuring prompts, connecting to tools (CRM, code repos), managing data for search, and measuring '
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 3.0s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to build a RAG pipeline with Mastra, including support for multiple chunking methods and embedding models like OpenAI and Cohere. [6]'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 5.0s · answered · coverage 1.0 · correct True  
  > "Consistent hashing is a technique used to distribute data evenly across servers, minimizing redistribution when servers are added or removed, mitigating hotspot key problems, and enabling automatic scaling and heterogeneity through virtual nodes. It maps servers and keys onto a hash ring, with keys stored on the first server encountered clockwise from the key's position. The approach helps balance"
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 4.8s · answered · coverage 1.0 · correct True  
  > "The rotors spin in alternating directions: Rotor #1 and Rotor #3 rotate positively with respect to the z-axis, while Rotor #2 and Rotor #4 rotate negatively with respect to the body's z-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 4.6s · answered · coverage 1.0 · correct True  
  > 'The guide explains that memory is crucial for agents to maintain contextual conversations over time, covering working memory for persistent user characteristics, hierarchical memory combining recent messages with long-term memories, and memory processors like TokenLimiter and ToolCallFilter to manage context size and filter content.'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 4.8s · answered · coverage 0.0 · correct False  
  > 'The system design interview simulates real-life problem solving where two co-workers collaborate on an ambiguous problem and come up with a solution that meets their goals [4]. Designing a system that supports millions of users is challenging and requires continuous refinement and endless improvement [2]. The right strategy and knowledge are vital to the success of an interview; the book provides '
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search support. It provides architectural patterns and trade-offs for building scalable systems, including middleware-based rate limiting, time-sorted unique IDs in 64-bit format, event tracking for analytics, adding authentication and retry mechanisms'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 2.0s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- **Prompt engineering**: Using formatting (capitalization, XML structure) and structured prompts to improve model performance.\n- **Data integration**: Connecting agents to core services (email, calendar, CRM, code repos) and using "agentic iP'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 4.8s · answered · coverage 1.0 · correct True  
  > "The key ideas from the quadcopter slides include: the quadcopter's 6-DOF nature with x, y, z position and Euler angles φ, θ, ψ; the role of mass and inertia (Ixx, Iyy, Izz) in determining flight characteristics like stability and maneuverability; motor torque generation via τ = Kt(I − I0); rotor configurations with specific rotation directions and positions; and the inertial frame reference with z"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.1s · answered · coverage 0.5 · correct False  
  > 'The main topics of the AI agents book include principles of building AI agents, prompt engineering and formatting, integration platforms (agentic iPaaS), data chunking and embeddings, vector databases, evaluation methods (evals), and security considerations in agent deployment.'
- **U01** What is the capital of Australia?  
  steps `search` · 2.1s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot. Ask me anything about the indexed documents instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 2.5s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant. I can help you with questions about AI agents, system design, or quadcopter dynamics from the indexed files. Ask me anything about those topics!"
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 4.7s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.0s · answered · coverage None · correct True  
  > 'The context passages do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 3.9s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.4s · answered · coverage None · correct True  
  > "That's a fun question, but I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite+wide+check` · 8.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 2.0s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite+wide+check` · 8.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 5.6s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: summaries|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 5.6s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 4.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 5.2s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search+topic` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, founder of Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 2.7s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.1s · answered · coverage 0.5 · correct False  
  > 'Step 1 - Understand the problem and establish design scope. Step 2 - Estimate scale and requirements. Step 3 - High-level design. Step 4 - Detailed design.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and mitigate hotspot key problems, ensuring data is more evenly spread across servers and preventing excessive access to a single shard from causing server overload. [5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components:** The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows:** It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Model Se'
- **W02** What is the AI agents book about?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes."
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.3s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W05** List the most important points of the system design book.  
  steps `search` · 1.1s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architecture design, database scaling (vertical and horizontal/sharding), consistent hashing, rate limiting, failure detection via gossip protocols, unique ID generation (Snowflake), and specific designs for URL shorteners, web crawlers, notification systems, chat applications, video processing, and storage systems.'
- **W06** What does the system design book cover?  
  steps `search` · 1.6s · answered · coverage 0.8 · correct False  
  > 'System design interviews, scalable architectures, database scaling, rate limiting, consistent hashing, failure detection, unique ID generation, and specific system designs like URL shorteners, web crawlers, notification systems, and chat applications.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents, search capabilities via cloud APIs or low-level tools, MCP primitives, multi-agent systems with hierarchical s'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 2.9s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a pattern of LLM-driven search that retrieves relevant bits from large corpora of proprietary information to include in any particular LLM call, and it covers giving agents access to knowledge bases with RAG.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 4.5s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 1.8s · answered · coverage 0.667 · correct False  
  > 'The book covers a systematic framework for system design interviews, emphasizing requirements understanding, scalability, and resilience. It details progression from single-server to multi-data center systems, database scaling (vertical and horizontal/sharding), consistent hashing, rate limiting, failure detection via gossip protocols, unique ID generation (e.g., Snowflake), and specific designs f'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.0s · answered · coverage 0.6 · correct False  
  > "From the quadcopter lecture you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 5.9s · answered · coverage 0.25 · correct False  
  > 'The Alex Xu System Design book walks through designing systems such as a search autocomplete system, YouTube, Google Drive, and other large-scale architectures including video processing and storage systems.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, model selection, and prompting strategies.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools; MCP uses HTTP servers/clients to wrap and query tools.\n- Mult'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 5.4s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to enrich text chunks with models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 8.6s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique that distributes data across servers using a hash ring to enable horizontal scaling and minimize key redistribution when servers change. It is widely used in systems like Amazon Dynamo and Apache Cassandra to balance load and support big data storage. The technique often employs virtual nodes to improve distribution and use'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 5.8s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis and is located parallel to the xy-plane, -45 degrees from the x-axis. Rotor #2 rotates negatively with respect to the body's z-axis and is located parallel to the xy-plane, -135 degrees from the x-axis. Rotor #3 has the same rotation direction as rotor #1 and is located parallel to the xy-plane, 135 degrees from the x-axis. Rotor #4 has the sa"
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 6.4s · answered · coverage 1.0 · correct True  
  > 'The guide explains that agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories. It details how Mastra implements this using lastMessages for conversation context, semantic recall for past interactions, and memory processors like TokenLi'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 5.4s · answered · coverage 1.0 · correct True  
  > 'The system design interview simulates real-life problem solving where two co-workers collaborate on an ambiguous problem and come up with a solution that meets their goals. [8] The right strategy and knowledge are vital to the success of an interview. [3] The system design includes authentication and rate-limiting to secure and control notification flow, a retry mechanism to handle delivery failur'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Key components like caching, CDNs, and load balancing improve performance and availability in distributed systems. [1]\n3. Database scaling uses vertical scaling to add power to existi'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive 24-part guide on building AI agents with large language models. It covers key components such as providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium le'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 9.3s · answered · coverage 1.0 · correct True  
  > "The key ideas from the quadcopter slides include: quadcopter dynamics covering position, velocity, and orientation in inertial and body frames; derivation of equations of motion using rotation matrices and Euler's equations; modeling of mass distribution and inertia; how applied torques generate angular acceleration; gyroscopic cross-coupling effects between rotational axes; motor torque equations"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > "The AI agents book covers building AI agents with large language models, key components like providers, models, prompts, tools, and memory; task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents adjusting properties at runtime, search capabilities via cloud APIs or low-level tools, MCP's server-"
- **U01** What is the capital of Australia?  
  steps `search` · 2.6s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot. Ask me anything about the indexed documents instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 2.8s · answered · coverage None · correct True  
  > "I don't have information about Tesla pricing in my documents. Ask me anything about AI agents, system design, or quadcopter dynamics instead!"
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 5.4s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.0s · answered · coverage None · correct True  
  > 'The passages do not state the battery capacity used by the quadcopter in the slides.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 4.4s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.8s · answered · coverage None · correct True  
  > "That's a fun question, but I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 3.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 2.4s · answered · coverage None · correct True  
  > 'I can only help with questions about the AI, system design, and quadcopter documents. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 3.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 2.2s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: both|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 6.2s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 4.3s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 4.9s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra, an open-source JavaScript agent framework.'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 4.9s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 2.6s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source. [1][3][4]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.2s · answered · coverage 0.75 · correct False  
  > 'The four steps are: Step 1 - Understand the problem and establish design scope; Step 2 - High-level design; Step 3 - Detailed design; Step 4 - Wrap-up and feedback. [1][2][4]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and ensure data is more evenly spread across servers, mitigating the hotspot key problem where excessive access to a specific shard could cause server overload. [2][5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components:** The guide covers building AI agents using large language models, focusing on providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows:** It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Model Selection & Prompting:'
- **W02** What is the AI agents book about?  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1, 2]"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W05** List the most important points of the system design book.  
  steps `search` · 2.0s · answered · coverage 0.8 · correct False  
  > 'The system design book covers a systematic framework for building scalable architectures, progressing from single-server setups to multi-data center systems. Key topics include separating web and database tiers, choosing relational vs. non-relational databases, implementing caching, CDNs, and load balancing for performance and availability, achieving stateless architectures, and automated deployme'
- **W06** What does the system design book cover?  
  steps `search` · 1.0s · answered · coverage 0.8 · correct False  
  > 'System design interviews, scalable architectures, database scaling, rate limiting, consistent hashing, failure detection, unique ID generation, and specific system designs like URL shorteners, web crawlers, notification systems, and chat applications.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents, search capabilities via cloud APIs or low-level tools, MCP primitives, multi-agent systems with hierarchical s'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 3.2s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a pattern of LLM-driven search that retrieves relevant bits from large corpora of proprietary information to include in LLM calls, and it covers giving agents access to knowledge bases with RAG, breaking down complex tasks with agentic workflows, and the key building blocks of agents including providers, models, prompts, tools, and memory.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 4.5s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 1.4s · answered · coverage 0.667 · correct False  
  > 'The book covers a systematic framework for system design interviews, progressing from single-server setups to complex multi-data center systems. It emphasizes understanding requirements and constraints, then details key components like caching, CDNs, load balancing, database scaling (vertical and sharding), consistent hashing, rate limiting, failure detection via gossip protocols, unique ID genera'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > "From the quadcopter lecture you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 4.2s · answered · coverage 0.5 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, video processing, and storage systems.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, and model selection.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools.\n- MCP uses servers wrapping tools over HTTP and clients to query/execute them.\n- Mu'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 3.7s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to enrich text chunks with models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 10.7s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique that distributes data across servers using a hash ring to enable horizontal scaling and minimize key redistribution when servers change. It is widely used in systems like Amazon Dynamo and Apache Cassandra to balance load and support big data storage. The technique often employs virtual nodes to improve distribution and use'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 5.1s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, and Rotor #2 rotates negatively with respect to the body's z-axis, with rotors positioned at alternating directions to control orientation."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 5.7s · answered · coverage 1.0 · correct True  
  > 'The guide explains that agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories. It details how Mastra implements this using lastMessages for conversation context, semantic recall for past interactions, and memory processors like TokenLi'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 6.3s · answered · coverage 1.0 · correct True  
  > 'The system design interview simulates real-life problem solving where two co-workers collaborate on an ambiguous problem and come up with a solution that meets their goals. [8] The right strategy and knowledge are vital to the success of an interview. [3] The system design includes authentication and rate-limiting to secure and control notification flow, a retry mechanism to handle delivery failur'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Key components like caching, CDNs, and load balancing improve performance and availability in distributed systems. [1]\n3. Database scaling uses vertical scaling to add power to existi'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive 24-part guide on building AI agents with large language models. It covers core components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium leve'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search` · 1.1s · answered · coverage 1.0 · correct True  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [2]"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The AI agents guide covers building AI agents with LLMs, key components like providers, models, prompts, tools, and memory; task breakdown, agentic workflows, retrieval-augmented generation; model selection, prompting strategies, and agent autonomy; dynamic agents adjusting properties at runtime; search capabilities via cloud APIs or low-level tools; MCP with servers and clients; ReAG recommending'
- **U01** What is the capital of Australia?  
  steps `search` · 2.7s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions based on the indexed documents. I don't have general knowledge about capitals. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 2.6s · answered · coverage None · correct True  
  > 'I can help with questions about AI agents, system design, or quadcopter dynamics. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 5.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 2.9s · answered · coverage None · correct True  
  > 'The provided context passages do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 6.4s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.7s · answered · coverage None · correct True  
  > "That's outside my scope! I can only answer questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those instead."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 8.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 2.1s · answered · coverage None · correct True  
  > 'I can only help with questions about the AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf documents. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite` · 11.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 2.0s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the indexed documents instead."