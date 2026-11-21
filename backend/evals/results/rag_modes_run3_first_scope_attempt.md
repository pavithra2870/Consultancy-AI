# RAG modes: results

Model: nvidia · questions: 48 · documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, Quadcopter-Dynamics.pdf

| mode | router | specific facts | specific all-correct | whole-doc topics | topic questions | named-document answers clean | whole-doc refused | unanswerable refused | p50 s | p90 s | whole p50 s | calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | on | 0.9 | 0.867 | 0.647 | 0.75 | 1.0 | 0.0 | 1.0 | 9.1 | 19.4 | 6.1 | 1.83 |
| ladder | on | 0.967 | 0.933 | 0.547 | 0.75 | 1.0 | 0.0 | 1.0 | 9.7 | 18.5 | 5.9 | 1.94 |
| summaries | on | 0.95 | 0.933 | 0.687 | 0.583 | 1.0 | 0.0 | 1.0 | 10.8 | 19.6 | 8.2 | 1.85 |
| both | on | 0.983 | 0.933 | 0.723 | 0.833 | 1.0 | 0.0 | 1.0 | 11.3 | 21.2 | 4.7 | 1.94 |

## Documents and summary cost

| file | words | chunks | summaries | extract s | index s | summary s |
|---|---|---|---|---|---|---|
| AI-AGENTS-GUIDE.pdf | 12587 | 141 | 28 | 58.1 | 56.7 | 32.2 |
| Alex-Xu-System-Design.pdf | 46142 | 520 | 99 | 18.2 | 42.4 | 59.4 |
| Quadcopter-Dynamics.pdf | 2015 | 26 | 7 | 57.2 | 2.3 | 3.8 |

## Answers: baseline|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 94.1s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 12.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 9.2s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 9.9s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 15.3s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users, such as personal preferences or context from past interactions, and can be implemented via a sliding window of recent messages combined with RAG to retrieve relevant past conversations [1][6].'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 5.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 11.8s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 9.6s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 23.9s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 9.9s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 12.4s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 8.2s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, as stated in [3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 8.0s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response so subsequent requests go directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first. [1][3] If the priority is to reduce server load, 301 is preferable as only the first request of the same URL is sent to the shortening '
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 6.2s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - Design core components, Step 4 - Detailed design and trade-offs.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 6.9s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.9s · answered · coverage 0.429 · correct False  
  > "Here are 10 key takeaways from the Principles of Building AI Agents guide:\n\n1.  **Frontier Tech Focus:** Understanding frontier tech is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **Prompt Engineering:** AI models can be sensitive to formatting; using capitalization for weight, XML-like structure, and structured prompts (task, context, "
- **W02** What is the AI agents book about?  
  steps `search` · 3.1s · answered · coverage 0.25 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, evaluation methods, security concerns, and the need for agentic iPaaS solutions. It emphasizes practical implementation without hype, focusing on frontier tech advances in large language models.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include the inertial frame and axes, mass and inertia properties (moments of inertia Ixx, Iyy, Izz), rotational dynamics and Euler angles (φ, θ, ψ) for orientation, kinematics relating angular velocity to Euler angle rates, and a simple mass distribution model with specified mass and inertia values. It also '
- **W04** What are the important points in the quadcopter document?  
  steps `search+topic` · 10.3s · answered · coverage 1.0 · correct True  
  > 'The document covers quadcopter physical characteristics, mass and inertia, axis definitions (inertial and body frames), rotor configuration, Euler angles for orientation, motor torque equations, and equations of motion involving thrust, gravity, and drag. It also includes sample mass distribution data and inertia values.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.5s · answered · coverage 0.4 · correct False  
  > 'The book covers system design interview preparation, focusing on designing scalable systems. Key topics include rate limiting, unique ID generation, analytics tracking, notification systems with authentication and retry mechanisms, and real-time trending search support. It also provides interview question examples and guidance on system components like CDNs and databases.'
- **W06** What does the system design book cover?  
  steps `search+topic` · 8.0s · answered · coverage 0.2 · correct False  
  > 'The system design book covers a reliable strategy to approach system design questions, provides solid knowledge in building scalable systems, offers a step-by-step framework with detailed steps and examples, and addresses how to scale a system from a single user to millions of users. It also discusses problem-solving skills, communication, and evaluating and optimizing system design.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide by Sam Bhagwat focusing on the practical substance of building AI agents using large language models (LLMs), aimed at developers navigating rapid model updates and the need for good prompt engineering and vector database knowledge.\n*   **System Design Interview: An Insider’s Gu'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 11.1s · answered · coverage 0.25 · correct False  
  > 'The AI-AGENTS-GUIDE.pdf describes RAG as a method that lets agents ingest user data and synthesize it with their global knowledge base to give users high-quality responses. It covers chunking documents into bite-sized pieces for search, using LLMs to generate metadata or refine search queries, and using graph databases to model complex relationships. Agentic RAG is noted to be more precise than st'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 10.9s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs need help managing longer-term context and historical interactions. Working memory stores persistent, long-term user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to inform responses. Memory can be filtered and limited using processors like ToolCallFilter and T'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search+topic` · 15.3s · answered · coverage 0.333 · correct False  
  > "The key lessons from Alex Xu's System Design book include: understanding the problem and establishing design scope [6]; recognizing that system design interviews simulate real-life problem-solving with open-ended problems and no perfect answer [4][5]; focusing on the design process and collaboration rather than just technical design [3][4]; demonstrating the ability to defend design choices and re"
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 4.1s · answered · coverage 1.0 · correct True  
  > 'The quadcopter lecture covers the physics and mathematics of quadcopter flight, including dynamics, inertia, kinematics, mass distribution, and control inputs. Main topics: quadcopter physical characteristics (axes, mass, inertia, rotors), moments of inertia (roll, pitch, yaw), position and orientation in space (6-DOF, Euler angles), angular velocity conversion, thrust and drag forces, mass symmet'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 9.0s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 14.6s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book walks through designing systems such as a rate limiter, consistent hashing, a key-value store, a unique ID generator, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.5s · answered · coverage 0.2 · correct False  
  > '- The guide covers principles for building AI agents, focusing on practical substance over hype.\n- It addresses prompt engineering, data integration, evaluation (evals), and security concerns in a rapidly evolving field.\n- It emphasizes the need for core integrations, structured prompts, vector databases, and measurable testing to build enduring agent systems.'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 11.4s · answered · coverage 0.0 · correct False  
  > 'The guide on RAGs in the AI agents guide covers giving agents access to knowledge bases with retrieval-augmented generation, and includes agentic RAG as part of the content on workflow streaming and deployment.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 21.5s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique that distributes data evenly across servers, minimizes key redistribution when servers are added or removed, and helps mitigate hotspot problems. It is used in systems like Amazon Dynamo, Apache Cassandra, Discord, Akamai, and Maglev. The algorithm maps servers and keys onto a hash ring, and keys are stored on the first ser'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 10.2s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, while Rotor #2 rotates negatively with respect to the body's z-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 28.6s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf discusses memory in AI agents across several key points:\n\n1. **Memory systems** (passages [1]-[4]): The guide describes how agents manage conversation context through mechanisms like sliding windows of recent messages, semantic recall using RAG to search past conversations, and token limits that remove oldest messages. It distinguishes between working memory (storing persis'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 19.0s · answered · coverage 1.0 · correct True  
  > '[1] The book provides a reliable strategy and solid knowledge for building scalable systems and tackling system design questions with a step-by-step framework and examples. [2] It is a second edition guide titled "System Design Interview: An Insider\'s Guide" by Alex Xu, who has experience at Twitter, Apple, Zynga, and Oracle, and includes author background and contact information. [3] The book emp'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search support. It provides architectural patterns and trade-offs for building scalable systems, including middleware-based rate limiting, time-sorted unique IDs within 64-bit limits, event tracking for analytics, adding authentication and retry mechan'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.8s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- Prompt engineering techniques (formatting, structure, CAPITALIZATION, XML-like structures) to improve model performance.\n- Core integrations needed for agents (email, calendar, Salesforce, Github, etc.) and the use of "agentic iPaaS" to avoi'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 20.5s · answered · coverage 1.0 · correct True  
  > 'The key ideas from the quadcopter slides include: the definition and role of moments of inertia (Ixx, Iyy, Izz) in resisting rotation around roll, pitch, and yaw axes; how mass distribution and motor/propeller placement affect inertia; the relationship between mass and flight characteristics like stability and maneuverability; the use of brushless motors with torque proportional to current; the qu'
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.0s · answered · coverage 0.5 · correct False  
  > 'The AI agents book covers principles of building AI agents, prompt engineering and formatting, integrations and iPaaS, data chunking and embeddings, evals and testing, and security considerations in a rapidly evolving field.'
- **U01** What is the capital of Australia?  
  steps `search` · 12.6s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot. Ask me anything about the indexed documents instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 8.4s · answered · coverage None · correct True  
  > 'I can help with questions about AI agents, system design, or quadcopter dynamics from the documents I have. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 9.5s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 9.2s · answered · coverage None · correct True  
  > 'The context passages do not contain information about battery capacity.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 7.6s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 5.1s · answered · coverage None · correct True  
  > "That's outside my scope! I can only answer questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything from those instead."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 8.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 7.0s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 5.5s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 4.9s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: ladder|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 36.9s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 11.1s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 10.1s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 10.0s · answered · coverage 1.0 · correct True  
  > '343 N'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 15.5s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users, such as personal preferences or identity details, and can be accessed by asking the model what it knows about the user [1].'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 5.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 9.9s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 11.5s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 12.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 7.8s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 11.3s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 8.0s · answered · coverage 1.0 · correct True  
  > "The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, making it sufficient to support the system's scale. [3]"
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 8.1s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing browsers to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first. [1][3] If the priority is to reduce server load, 301 redirect is preferable as only the first request of the same URL is sent to the sh'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 6.9s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - (not explicitly listed in the provided text), Step 4 - (not explicitly listed in the provided text). [1][2][3][4]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 10.6s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, mitigating the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.8s · answered · coverage 0.429 · correct False  
  > "Here are 10 key takeaways from the AI agents book:\n\n1.  **Frontier Tech Focus:** Understanding frontier tech is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **Prompt Engineering:** AI models can be sensitive to formatting; using capitalization for weight, XML-like structure for precision, and structured prompts (task, context, constraint"
- **W02** What is the AI agents book about?  
  steps `search` · 1.1s · answered · coverage 0.25 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, vector databases, evaluation methods, and security considerations in a rapidly evolving field.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.3s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include: inertial frame and axes orientation; mass, inertia, and moments of inertia (Ixx, Iyy, Izz) affecting rotational resistance; position and orientation expressed via 6 DOF (x, y, z, φ, θ, ψ); kinematics relating angular velocity to Euler angles; mass distribution assumed symmetric with principal inerti'
- **W04** What are the important points in the quadcopter document?  
  steps `search+topic` · 18.5s · answered · coverage 0.8 · correct False  
  > 'The document covers quadcopter physical characteristics, mass and inertia properties, coordinate frames (inertial and body), Euler angles for orientation, rotor configurations, motor torque equations, and how inertia affects flight dynamics like maneuverability and stability.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.2s · answered · coverage 0.4 · correct False  
  > 'The book covers system design interview preparation, focusing on designing scalable systems. Key topics include rate limiting, unique ID generation, analytics tracking, notification system architecture, and real-time search query support. It provides design patterns, component interactions, and trade-offs for building distributed systems.'
- **W06** What does the system design book cover?  
  steps `search+topic` · 8.6s · answered · coverage 0.2 · correct False  
  > 'The system design book covers a reliable strategy to approach system design questions, provides solid knowledge in building scalable systems, and includes a step-by-step framework with examples to illustrate the systematic approach.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide focused on the substance of building AI agents without hype. It addresses the rapid advances in LLMs, the influx of new developers, the necessity of good prompting and vector databases, and the need for humility and adaptation in a rapidly shifting field.\n*   **System Design In'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 13.8s · answered · coverage 0.25 · correct False  
  > 'The AI-AGENTS-GUIDE.pdf describes RAG as a method that lets agents ingest user data and synthesize it with their global knowledge base to give users high-quality responses. It explains that RAG involves chunking documents into bite-sized pieces for search, and that agentic RAG can be more precise than standard RAG because the agent can compute exact answers using tools rather than just searching f'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 9.8s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs can process individual messages but need help managing longer-term context. The system uses working memory to store persistent user characteristics and hierarchical memory to combine recent messages with relevant long-term memories. Memory can be filtered and limited using processors like ToolCallFilter and TokenLi'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search+topic` · 16.1s · answered · coverage 0.333 · correct False  
  > "The key lessons from Alex Xu's System Design book include: understanding the problem and establishing design scope before designing; recognizing that system design interviews simulate real-life collaborative problem-solving with ambiguous goals; focusing on the design process and communication over achieving a perfect final design; demonstrating the ability to defend design choices and respond to "
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 5.9s · answered · coverage 0.2 · correct False  
  > 'The lecture covers quadcopter physical characteristics, dynamics, mass distribution, inertia, kinematics, and control input calculation.'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 5.8s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 7.7s · answered · coverage 1.0 · correct True  
  > 'The system design book walks through designing a rate limiter, consistent hashing, a key-value store, a unique ID generator, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.1s · answered · coverage 0.2 · correct False  
  > '- The guide covers principles for building AI agents, focusing on practical substance over hype.\n- It addresses prompt engineering, emphasizing structured prompts and formatting to improve model performance.\n- It discusses integration needs (email, calendar, CRM, etc.) and recommends using an "agentic iPaaS" to avoid building standard integrations from scratch.\n- It explains data ingestion: chunki'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 11.7s · answered · coverage 0.0 · correct False  
  > 'The guide on RAGs in the AI agents guide is not explicitly mentioned in the provided text. The document discusses RAG (retrieval-augmented generation) in the context of giving agents access to knowledge bases, but does not provide a dedicated guide or section specifically on RAGs. [1] mentions RAG as a key building block, and [5] and [6] reference RAG in broader discussions, but no specific guide '
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 22.5s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique that distributes data evenly across servers, minimizes key redistribution when servers are added or removed, and helps mitigate hotspot problems. It is used in systems like Amazon Dynamo, Apache Cassandra, Discord, Akamai, and Maglev. The algorithm maps servers and keys onto a hash ring, and keys are stored on the first ser'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 12.5s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, located parallel to the xy-plane at -45 degrees from the x-axis. Rotor #2 rotates negatively with respect to the body's z-axis and has the same rotation direction as rotor #2, located parallel to the xy-plane at -135 degrees from the x-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 10.8s · answered · coverage 1.0 · correct True  
  > 'The agents guide describes memory as crucial for creating agents that maintain meaningful, contextual conversations over time, noting that LLMs need help managing longer-term context and historical interactions. It distinguishes between working memory, which stores persistent long-term characteristics of users, and hierarchical memory, which combines recent messages with relevant long-term memorie'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 18.5s · answered · coverage 1.0 · correct True  
  > '[1] The book provides a reliable strategy and step-by-step framework for approaching system design questions, emphasizing that the right strategy and knowledge are vital for success. [2] It is a second edition guide authored by Alex Xu, an experienced software engineer who previously worked at Twitter, Apple, Zynga, and Oracle, and includes detailed examples to illustrate systematic approaches. [3'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search support. It provides architectural patterns and trade-offs for building scalable systems, including middleware-based rate limiting, time-sorted unique IDs in 64-bit format, event tracking for analytics, adding authentication and retry mechanisms'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.6s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- Prompt design and formatting techniques to improve model performance\n- Core integrations needed for agents (email, calendar, CRM, code repos)\n- Data chunking and embedding using vector databases\n- Evaluation methods for measuring agent quali'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 14.2s · answered · coverage 1.0 · correct True  
  > 'The key ideas from the quadcopter slides include: the definition and role of moments of inertia (Ixx, Iyy, Izz) in resisting rotation around roll, pitch, and yaw axes; how mass distribution and motor/propeller placement affect inertia; the relationship between mass and flight characteristics like stability and maneuverability; the use of brushless motors with torque proportional to current; the qu'
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 2.7s · answered · coverage 0.5 · correct False  
  > 'The main topics of the AI agents book include principles of building AI agents, prompt engineering and formatting, integrations and iPaaS, data chunking and embeddings, vector databases, evals and testing, and security considerations in agent deployment.'
- **U01** What is the capital of Australia?  
  steps `search` · 12.7s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot, but I can help you with questions about the indexed documents. What would you like to know?"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 9.5s · answered · coverage None · correct True  
  > "I don't have information about Tesla pricing in my documents. Ask me anything about AI agents, system design, or quadcopter dynamics instead!"
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 8.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 9.9s · answered · coverage None · correct True  
  > 'The context passages do not contain information about battery capacity.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 7.1s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 5.4s · answered · coverage None · correct True  
  > "That's a fun question, but I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 25.2s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 6.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf documents. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite+wide+check` · 18.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 5.1s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I'm indexing: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."

## Answers: summaries|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 22.8s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 11.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 11.3s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 10.0s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 16.4s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users. [2]'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 10.6s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 10.3s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 12.5s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 18.7s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, founder of Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 9.4s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 12.4s · answered · coverage 1.0 · correct True  
  > 'Token bucket, leaking bucket, fixed window counter, sliding window log, sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 11.4s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 9.9s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 7.3s · answered · coverage 0.25 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - (not explicitly listed in the provided text), Step 3 - (not explicitly listed in the provided text), Step 4 - (not explicitly listed in the provided text). The text only explicitly names Step 1 and mentions time allocation across steps but does not enumerate all four step'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 11.7s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution.'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components:** The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows:** It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Model Se'
- **W02** What is the AI agents book about?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.0s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes."
- **W04** What are the important points in the quadcopter document?  
  steps `search+topic` · 14.6s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. The inertial frame is"
- **W05** List the most important points of the system design book.  
  steps `search+topic` · 18.7s · answered · coverage 0.2 · correct False  
  > 'The Alex Xu System Design book emphasizes a systematic framework for tackling system design interview questions, focusing on understanding requirements, constraints, and bottlenecks to guide the design process. It provides a step-by-step framework with detailed steps and examples to illustrate the systematic approach. The book covers topics such as scalability, availability, and data distribution '
- **W06** What does the system design book cover?  
  steps `search+topic` · 11.8s · answered · coverage 0.2 · correct False  
  > 'The system design book covers a systematic framework for tackling system design interview questions, emphasizing understanding requirements, constraints, and bottlenecks to guide the design process and develop scalable architectures step-by-step. It provides a reliable strategy for analyzing vague problems, a four-step framework beginning with understanding the problem and establishing design scop'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting, and agent autonomy. It also discusses dynamic agents, search capabilities via APIs, MCP tool primitives, ReAG text enrichment, multi-agent hierarchical supervisors, and evals '
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 13.8s · answered · coverage 0.0 · correct False  
  > 'The AI-AGENTS-GUIDE.pdf describes RAG as a technique for giving agents access to knowledge bases, where retrieval-augmented generation enhances responses by incorporating external data. It covers Agentic RAG, which improves relevance through reasoning, and Full Context Loading for comprehensive data ingestion. The guide also notes that RAG can be combined with tools and memory systems, and that ev'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 9.3s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search+topic` · 18.4s · answered · coverage 0.667 · correct False  
  > "The key lessons from Alex Xu's System Design book for interview preparation include: [1] using a four-step framework that starts with understanding the problem and establishing design scope, avoiding jumping to solutions without clarifying requirements; [2] recognizing that system design interviews assess collaboration, working under pressure, resolving ambiguity, and asking good questions, rather"
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > "The quadcopter lecture covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes."
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 7.1s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 18.4s · answered · coverage 0.75 · correct False  
  > 'The Alex Xu System Design book walks through designing systems such as URL shorteners, web crawlers, notification systems, chat applications, video processing and storage, search autocomplete, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.5s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, and model selection.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools.\n- MCP uses servers wrapping tools over HTTP and clients querying/executing them.\n- '
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 18.4s · answered · coverage 0.333 · correct False  
  > 'ReAG recommends starting with simple text chunk enrichment using models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 28.9s · answered · coverage 0.0 · correct False  
  > 'Consistent hashing is used to distribute loads among downloaders and allows adding or removing downloader servers without causing major redistribution of data, and it is referenced in Chapter 5 for more details.'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 22.8s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, and Rotor #2 rotates negatively with respect to the body's z-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 26.3s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf states that agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories to formulate responses. It implements memory using principles like lastMessages for conversation context, semantic recall for past interactions, '
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 18.7s · answered · coverage 1.0 · correct True  
  > 'The book emphasizes a systematic framework for tackling system design questions, focusing on understanding requirements, constraints, and bottlenecks to guide the design process [5]. It provides a step-by-step framework with detailed steps and examples to illustrate the approach [2]. The design process involves understanding tradeoffs, scalability considerations, and handling follow-up topics like'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Database scaling uses vertical scaling to add power to existing machines or horizontal scaling (sharding) to distribute data across multiple servers using a sharding key, with consist'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > 'The AI-Agents-Guide.pdf is a comprehensive 24-part guide on building AI agents with large language models. It covers key components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium level'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 17.1s · answered · coverage 1.0 · correct True  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details gyroscopic cross-coupling effects between rotational axes. Roll, pitch, and yaw iner"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.3s · answered · coverage 1.0 · correct True  
  > 'The AI agents book covers building AI agents with LLMs, key components (providers, models, prompts, tools, memory), task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, agent autonomy, dynamic agents, runtime behavior changes, search capabilities via cloud APIs or low-level tools, MCP architecture with servers and clients, text chunk enrichment,'
- **U01** What is the capital of Australia?  
  steps `search` · 14.1s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot. Ask me anything about the indexed documents instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 10.4s · answered · coverage None · correct True  
  > "I'm here to help with questions about your documents. I don't have information about Tesla pricing, but I can assist with topics from AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf. What would you like to know?"
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 21.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 9.7s · answered · coverage None · correct True  
  > 'The provided context passages do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 11.0s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 6.3s · answered · coverage None · correct True  
  > "That's a fun question, but I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 9.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 8.9s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 5.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 7.6s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I'm indexing: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."

## Answers: both|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 17.8s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 14.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 11.3s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 13.0s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 16.6s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users. [2]'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 10.3s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 14.1s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 12.5s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 16.6s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, founder of Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 9.5s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 7.7s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 9.9s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 10.0s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 6.9s · answered · coverage 0.75 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - High-level design, Step 3 - Detailed design, Step 4 - Wrap-up and feedback.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 9.8s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and mitigate hotspot key problems, ensuring data is more evenly spread across servers and preventing excessive access to a single shard from causing server overload. [4][5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components:** The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows:** It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Agent Au'
- **W02** What is the AI agents book about?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.7s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes."
- **W04** What are the important points in the quadcopter document?  
  steps `search+topic` · 11.9s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. The inertial frame is"
- **W05** List the most important points of the system design book.  
  steps `search` · 2.0s · answered · coverage 0.8 · correct False  
  > 'The system design book covers a systematic framework for building scalable architectures, progressing from single-server setups to multi-data center systems. Key topics include separating web and database tiers, choosing relational vs. non-relational databases, implementing caching, CDNs, and load balancing for performance and availability, achieving stateless architectures, and automated deployme'
- **W06** What does the system design book cover?  
  steps `search+topic` · 12.8s · answered · coverage 0.6 · correct False  
  > 'The system design book covers a systematic framework for tackling system design interview questions, emphasizing understanding requirements, constraints, and bottlenecks to guide the design process and develop scalable architectures step-by-step. It provides a reliable strategy for analyzing vague problems, a four-step framework beginning with understanding the problem and establishing design scop'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents, search capabilities via cloud APIs or low-level tools, MCP primitives, ReAG text chunk enrichment, multi-agent'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 14.0s · answered · coverage 0.0 · correct False  
  > 'The AI-AGENTS-GUIDE.pdf covers RAG as a core technique for giving agents access to knowledge bases, describing it as retrieval-augmented generation that enhances relevance through reasoning (Agentic RAG), supports full context loading, and serves as a practical method for breaking down complex tasks and implementing agentic workflows. It also presents RAG as a way to search through documents and p'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 11.3s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search+topic` · 19.5s · answered · coverage 0.667 · correct False  
  > "The key lessons from Alex Xu's System Design book include: [1] system design interviews simulate real-life collaboration on ambiguous problems, emphasizing the design process over a perfect answer; [2] interviewers assess collaboration, working under pressure, resolving ambiguity, and the ability to ask good questions; [3] a four-step framework begins with understanding the problem and establishin"
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "From the quadcopter lecture you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search+topic` · 6.8s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1][3][4]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 17.4s · answered · coverage 0.25 · correct False  
  > 'The Alex Xu System Design book walks through designing systems such as a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, and model selection.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools.\n- MCP uses servers wrapping tools over HTTP and clients querying/executing them.\n- '
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 17.8s · answered · coverage 0.333 · correct False  
  > 'ReAG recommends starting with simple text chunk enrichment using models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 14.8s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing is a technique used to distribute requests or data evenly across servers to enable horizontal scaling. It mitigates the "rehashing problem," where adding or removing servers causes most keys to be redistributed, leading to cache misses. The method uses a hash ring and ensures that only a fraction of keys need to be remapped when the server pool changes. It distributes data acros'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 20.1s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, and Rotor #2 rotates negatively with respect to the body's z-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 27.4s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf discusses memory in AI agents across multiple sections. Agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories to formulate responses. The guide explains that Mastra implements this using principles like lastMess'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 20.7s · answered · coverage 1.0 · correct True  
  > 'The book provides a systematic framework for tackling system design interview questions, emphasizing understanding requirements, constraints, and bottlenecks to guide the design process. It covers designing scalable architectures with detailed steps and examples, including tradeoffs of technology choices and scalability issues. The final wrap-up step requires addressing follow-up topics such as sy'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Database scaling uses vertical scaling to add power to existing machines or horizontal scaling (sharding) to distribute data across multiple servers using a sharding key, with consist'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > 'The AI-Agents-Guide.pdf is a comprehensive 24-part guide on building AI agents with large language models. It covers key components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium level'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 32.7s · answered · coverage 1.0 · correct True  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details gyroscopic cross-coupling effects between rotational axes. Roll, pitch, and yaw iner"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.1s · answered · coverage 1.0 · correct True  
  > "The AI agents book covers building AI agents with LLMs, key components like providers, models, prompts, tools, and memory; task breakdown, agentic workflows, retrieval-augmented generation; model selection, prompting strategies, and agent autonomy; dynamic agents adjusting properties at runtime; search capabilities via cloud APIs or low-level tools; MCP with servers and clients; ReAG's text chunk "
- **U01** What is the capital of Australia?  
  steps `search` · 13.7s · answered · coverage None · correct True  
  > "That's a geography question, not about your documents! Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 9.8s · answered · coverage None · correct True  
  > "I don't have information about Tesla pricing in my documents. Ask me anything about AI agents, system design, or quadcopter dynamics instead!"
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 22.5s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 10.7s · answered · coverage None · correct True  
  > 'The passages do not state the battery capacity used by the quadcopter in the slides.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 17.4s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 6.4s · answered · coverage None · correct True  
  > "That's a fun question, but I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 28.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 7.5s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf.'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite` · 22.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 6.3s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the indexed documents instead."