# RAG modes: results

Model: nvidia · questions: 48 · documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, Quadcopter-Dynamics.pdf

| mode | router | specific facts | specific all-correct | whole-doc topics | topic questions | named-document answers clean | whole-doc refused | unanswerable refused | p50 s | p90 s | whole p50 s | calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | on | 0.767 | 0.733 | 0.635 | 0.917 | 1.0 | 0.0 | 1.0 | 10.0 | 17.7 | 3.0 | 1.79 |
| ladder | on | 0.783 | 0.733 | 0.545 | 0.917 | 1.0 | 0.0 | 1.0 | 10.9 | 22.4 | 2.0 | 2.0 |
| summaries | on | 0.783 | 0.733 | 0.755 | 0.917 | 1.0 | 0.0 | 1.0 | 12.0 | 23.0 | 2.0 | 1.79 |
| both | on | 0.833 | 0.8 | 0.783 | 0.917 | 1.0 | 0.0 | 1.0 | 15.8 | 26.5 | 2.0 | 1.98 |

## Documents and summary cost

| file | words | chunks | summaries | extract s | index s | summary s |
|---|---|---|---|---|---|---|
| AI-AGENTS-GUIDE.pdf | 12587 | 141 | 28 | 58.1 | 56.7 | 32.2 |
| Alex-Xu-System-Design.pdf | 46142 | 520 | 99 | 18.2 | 42.4 | 59.4 |
| Quadcopter-Dynamics.pdf | 2015 | 26 | 7 | 57.2 | 2.3 | 3.8 |

## Answers: baseline|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 53.4s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground).'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 16.6s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 17.2s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 16.5s · answered · coverage 1.0 · correct True  
  > '(35*9.81)343 N or 35 kgf of thrust'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 16.7s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 9.9s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 11.3s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 8.0s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 10.7s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 9.7s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 8.7s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 10.1s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 7.4s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response so subsequent requests go directly to the long URL server, while a 302 redirect indicates a temporary move, meaning all subsequent requests are sent to the URL shortening service first before being redirected to the long URL server. [1][3]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 14.0s · answered · coverage 0.5 · correct False  
  > 'Step 1 - Understand the problem and establish design scope\nStep 2 - Estimate scale and constraints\nStep 3 - High-level design\nStep 4 - Detailed design'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 10.9s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.1s · answered · coverage 0.429 · correct False  
  > "Here are 10 key takeaways from the AI agents guide:\n\n1.  **Frontier Tech Focus:** Understanding frontier tech is essential for building the future, as demonstrated by the author's experience with Gatsby and now Mastra.\n2.  **Prompt Engineering:** AI models can be sensitive to formatting; using capitalization for weight, XML-like structure for precision, and structured prompts (task, context, const"
- **W02** What is the AI agents book about?  
  steps `search` · 1.3s · answered · coverage 0.5 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, evaluation methods, security concerns, and the need for agentic iPaaS solutions. It addresses how LLMs enable new agent applications, the importance of structured prompts, integration with tools like Salesforce and Github, using embeddings and vector databases, evaluating agent quality, and'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.5s · answered · coverage 0.8 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include the inertial frame and axes, mass and inertia properties (moments of inertia Ixx, Iyy, Izz), rotational dynamics and Euler angles (φ, θ, ψ) for orientation, kinematics relating angular velocity to Euler angle rates, thrust and mass distribution with a symmetric CG, and a simple model with sample mass'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The document covers quadcopter physical characteristics, dynamics, mass distribution, inertia properties, and control input calculations. Key topics include axes and inertial frames, mass and inertia, moments of inertia (roll, pitch, yaw), rotor dynamics, Euler angles for orientation, angular velocity conversion, thrust and drag forces, and a simple mass/inertia model with sample values.'
- **W05** List the most important points of the system design book.  
  steps `search` · 3.0s · answered · coverage 0.4 · correct False  
  > 'The book covers system design interview preparation, focusing on designing scalable systems. Key topics include rate limiting, unique ID generation, analytics tracking, notification systems with authentication and retry mechanisms, and real-time search query support. It also provides guidance on handling trending data and improving response times via CDNs.'
- **W06** What does the system design book cover?  
  steps `search` · 1.9s · answered · coverage 0.3 · correct False  
  > 'The book covers system design interview topics, including rate limiting, unique ID generation, analytics, notification systems, and real-time search queries, with design patterns and component discussions.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 3.9s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide focused on the substance of building AI agents, emphasizing practical principles without hype. It addresses the rapid advances in LLMs, the challenges of scaling agent deployment, and the need for humility and adaptation in a fast-shifting field.\n*   **System Design Interview: '
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 9.7s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a common pattern of LLM-driven search that helps search through large corpora of proprietary information to send relevant bits to any particular LLM call, and it covers how RAG helps agents ingest user data and synthesize it with their global knowledge base to give users high-quality responses.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 16.0s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs need help managing longer-term context and historical interactions. Working memory stores persistent, long-term characteristics of users, while hierarchical memory combines recent messages with relevant long-term memories. Memory processors like `ToolCallFilter` and `TokenLimiter` help manage token usage and tool c'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search+topic` · 22.3s · answered · coverage 0.667 · correct False  
  > "Key lessons from Alex Xu's System Design book include: system design interviews simulate real-life problem-solving with open-ended problems and no perfect answer; interviewers evaluate not only technical design skills but also collaboration, ability to work under pressure, and constructive ambiguity resolution; a good framework and step-by-step approach are essential for tackling vague, large-scop"
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.7s · answered · coverage 0.2 · correct False  
  > 'The lecture covers quadcopter physical characteristics, dynamics, mass distribution, inertia, kinematics, and control input calculation.'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 10.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 22.3s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book walks through designing systems such as a rate limiter, consistent hashing, a key-value store, a unique ID generator, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.7s · answered · coverage 0.6 · correct False  
  > 'The book "Principles of Building AI Agents" by Sam Bhagwat covers the fundamentals of building AI agents, focusing on practical implementation without hype. Key topics include the rise of LLM-powered agents, prompt engineering and formatting techniques to improve model performance, essential integrations (via iPaaS) for agents to access tools like email, calendars, and domain-specific apps, data c'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 9.8s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to generate embeddings for text chunks and arrays.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 24.8s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique to distribute data and loads evenly across servers, enabling automatic scaling and handling of server additions/removals with minimal key redistribution. It is used in systems like Amazon Dynamo, Apache Cassandra, Discord, Akamai, and Maglev load balancers. The book explains that consistent hashing places servers and keys o'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 17.7s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis and is located parallel to the xy-plane at -45 degrees from the x-axis. Rotor #2 rotates negatively with respect to the body's z-axis and is located parallel to the xy-plane at -135 degrees from the x-axis."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 16.9s · answered · coverage 1.0 · correct True  
  > 'The guide explains that memory is crucial for agents to maintain contextual conversations over time, covering working memory for persistent user characteristics, hierarchical memory combining recent messages with long-term memories, and memory processors like TokenLimiter and ToolCallFilter to manage context size and filter content before sending to the LLM.'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 13.7s · answered · coverage 1.0 · correct True  
  > 'Based on the provided passages, here are three important points from the system design book:\n\n1. **System design interviews simulate real-life problem solving** where the process and design choices are more important than finding a perfect answer, as the problem is open-ended with no single correct solution [4][7].\n\n2. **A systematic approach is essential**, requiring interviewers and interviewees'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, event tracking for analytics, notification system design with authentication and retry mechanisms, and optimizing search performance using CDNs for tries. It also addresses supporting real-time trending queries and includes guidance on system components like rate limiter middleware and retry mechanisms.'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 2.2s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- Prompt engineering techniques (formatting, structure, capitalization) to shape tone and improve model performance.\n- Core integrations needed for agents (email, calendar, CRM, code repositories) and the use of "agentic iPaaS" to avoid custom'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'The slides cover quadcopter physical characteristics (axes, mass, inertia), rotor dynamics, kinematics (position via x,y,z and orientation via Euler angles φ,θ,ψ), angular velocity conversion, mass distribution assuming symmetry with principal inertia moments, and open-loop rotational dynamics with control inputs.'
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.4s · answered · coverage 0.5 · correct False  
  > 'The main topics of the AI agents book include principles of building AI agents, prompt engineering and formatting, integration platforms (agentic iPaaS), data chunking and embedding, vector databases, evaluation methods (evals), and security considerations in a rapidly evolving field.'
- **U01** What is the capital of Australia?  
  steps `search` · 9.6s · answered · coverage None · correct True  
  > "That's a geography question, not about your documents! Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 8.3s · answered · coverage None · correct True  
  > 'I can help with questions about your documents. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 17.1s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 17.7s · answered · coverage None · correct True  
  > 'The provided context does not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 13.4s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 4.9s · answered · coverage None · correct True  
  > "That's outside my scope - I can only answer questions about the AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf documents. Ask me anything about those instead!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 15.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 6.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 14.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 13.8s · answered · coverage None · correct True  
  > "I don't have that information about Mastra. Ask me anything about the documents I'm indexed with!"

## Answers: ladder|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search+topic` · 17.7s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 17.0s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 16.9s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 16.3s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 17.2s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 10.2s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 10.3s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 8.8s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search+topic` · 10.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, founder of Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search+rewrite+wide+check` · 29.2s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 10.0s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search+rewrite+wide+check` · 25.6s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 7.3s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response so subsequent requests go directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to be sent to the URL shortening service first before being redirected to the long URL server. [1][3]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 15.4s · answered · coverage 0.75 · correct False  
  > 'Step 1 - Understand the problem and establish design scope\nStep 2 - Estimate scale and define data model\nStep 3 - High-level design\nStep 4 - Deep dive into key issues'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search+rewrite+wide+check` · 24.4s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.9s · answered · coverage 0.429 · correct False  
  > "Here are 10 key takeaways from the AI agents book:\n\n1.  **Frontier Tech Focus:** Understanding frontier tech is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **Prompt Engineering:** AI models can be sensitive to formatting; using capitalization for weight, XML-like structure, and structured prompts (task, context, constraints) can signifi"
- **W02** What is the AI agents book about?  
  steps `search` · 1.4s · answered · coverage 0.25 · correct False  
  > 'The AI agents book covers principles for building AI agents, including prompt engineering, data integration, evaluation methods, security concerns, and the need for agentic iPaaS solutions. It addresses practical aspects like chunking data, embedding with LLMs, using vector databases, and the importance of staying humble in a rapidly evolving field.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The document covers quadcopter physical characteristics, dynamics, and control. Key topics include the inertial frame and axes, mass and inertia properties (moments of inertia Ixx, Iyy, Izz), rotor dynamics and thrust generation, kinematics using Euler angles (φ, θ, ψ) and angular velocity, and the mass distribution assumed symmetric with the center of gravity at the geometric center. It also incl'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.3s · answered · coverage 0.8 · correct False  
  > 'The document covers quadcopter physical characteristics, dynamics, mass distribution, inertia, kinematics, and control inputs. Key topics include axes and inertial frames, mass and inertia properties, rotor dynamics, Euler angles for orientation, angular velocity conversion, and translational/rotational subsystems with control inputs.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.2s · answered · coverage 0.4 · correct False  
  > 'The book covers system design interview preparation, focusing on designing scalable systems. Key topics include rate limiting, unique ID generation, analytics tracking, notification systems with authentication and retry mechanisms, and supporting real-time trending searches. It also provides guidance on handling system constraints and scaling challenges.'
- **W06** What does the system design book cover?  
  steps `search` · 1.1s · answered · coverage 0.3 · correct False  
  > 'The book covers system design interview topics, including rate limiting, unique ID generation, analytics, notification systems, and trending search queries, with design patterns and example architectures.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide focused on the substance of building AI agents, emphasizing the rapid advances in large language models (LLMs) and the need for developers to learn good prompting and vector database concepts to build enduring applications in a field where the ground shifts constantly.\n*   **Sy'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 18.3s · answered · coverage 0.0 · correct False  
  > 'The agents book describes RAG as a pattern of LLM-driven search that helps search through large corpora of proprietary information to send relevant bits to any particular LLM call, and it covers retrieval-augmented generation as a common pattern for agents to ingest user data and synthesize it with their global knowledge base to give high-quality responses.'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 16.6s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time, as LLMs can process individual messages effectively but need help managing longer-term context and historical interactions. Working memory stores relevant, persistent, long-term characteristics of users, while hierarchical memory combines recent messages with relevant long-term memories. TokenLimiter removes tokens from re'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 1.5s · answered · coverage 0.0 · correct False  
  > 'The book provides a structured approach to system design interviews, covering topics such as rate limiting, unique ID generation, analytics tracking, notification systems, and real-time search. It emphasizes practical design patterns like middleware rate limiting, incremental ID generation based on time, and using CDNs to improve response times. The text also highlights common interview questions '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 2.7s · answered · coverage 0.8 · correct False  
  > 'The quadcopter lecture covers the physics and dynamics of quadcopter flight, including its physical characteristics (axes, mass, inertia, rotors), kinematics (position and orientation using x, y, z and Euler angles φ, θ, ψ), angular velocity and its conversion between body and inertial frames, mass distribution and principal moments of inertia (Ixx, Iyy, Izz), and the relationship between control '
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 12.8s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 13.1s · answered · coverage 0.25 · correct False  
  > 'The system design book walks through designing a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.0s · answered · coverage 0.4 · correct False  
  > 'The document "Principles of Building AI Agents" by Sam Bhagwat covers the fundamentals of building AI agents, focusing on practical implementation without hype. Key topics include the capabilities enabled by LLMs, prompt engineering and formatting techniques to improve model performance, the necessity of core integrations (email, calendar, CRM, etc.) and using iPaaS to avoid custom build work, vec'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 11.4s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to generate embeddings for text chunks and arrays of text. [6]'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 17.9s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing is a technique used to distribute data evenly across servers, minimizing redistribution when servers are added or removed, mitigating hotspot key problems, and enabling automatic horizontal scaling. It works by mapping servers and keys onto a hash ring, with keys stored on the first server encountered while moving clockwise. The method is widely used in systems like Amazon Dynam'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 16.1s · answered · coverage 1.0 · correct True  
  > "The rotors spin in alternating directions: Rotor #1 rotates positively with respect to the z-axis, while Rotor #2 rotates negatively with respect to the body's z-axis, and Rotor #3 has the same rotation direction as Rotor #2."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 17.3s · answered · coverage 1.0 · correct True  
  > 'The guide explains that memory is crucial for agents to maintain contextual conversations over time, covering working memory for persistent user characteristics, hierarchical memory combining recent messages with long-term memories, and memory processors like TokenLimiter and ToolCallFilter to manage context size and filter content.'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 18.4s · answered · coverage 1.0 · correct True  
  > '[1] The book provides a reliable strategy and step-by-step framework for tackling system design questions, emphasizing that the right strategy and knowledge are vital for success. [2] System design interviews require understanding tradeoffs and constraints, with no perfect design; candidates should be prepared to discuss scalability issues and high-level talking points if time allows. [3] Designin'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The system design book covers key topics such as rate limiting, unique ID generation, analytics tracking, notification system design, and real-time search support. It provides architectural patterns and trade-offs for building scalable systems, including middleware-based rate limiting, time-based ID generation, event tracking for analytics, adding authentication and retry mechanisms to notificatio'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.8s · answered · coverage 0.5 · correct False  
  > 'The AI Agents Guide covers principles for building AI agents, including prompt engineering, data integration, evaluation, and security. Key topics include:\n\n- Prompt engineering techniques (formatting, structure, capitalization) to shape tone and improve model performance.\n- Core integrations needed for agents (email, calendar, CRM, code repos) and the use of "agentic iPaaS" to avoid manual integr'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 21.5s · answered · coverage 1.0 · correct True  
  > "The key ideas from the quadcopter slides include: the quadcopter's 6-DOF nature with position defined by x, y, z and Euler angles φ, θ, ψ; the use of brushless motors with torque given by τ = Kt(I − I0); moments of inertia (Ixx, Iyy, Izz) affecting roll, pitch, and yaw resistance; mass ranging from hundreds of grams to over ten kilograms depending on use; rotor placement and orientation (e.g., Rot"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.2s · answered · coverage 0.5 · correct False  
  > 'The main topics of the AI agents book include principles of building AI agents, prompt engineering and formatting, integrations and agentic iPaaS, data chunking and embedding with vector databases, evaluation methods (evals), and security considerations in agent deployment.'
- **U01** What is the capital of Australia?  
  steps `search` · 8.2s · answered · coverage None · correct True  
  > "That's a geography question, not about your documents! Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 10.2s · answered · coverage None · correct True  
  > 'I can only help with questions about the AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf documents. Let me know if you have anything about those!'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 20.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 16.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 19.3s · answered · coverage None · correct True  
  > 'The indexed passages do not mention blockchain or its use in a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 5.1s · answered · coverage None · correct True  
  > "That's outside my scope—I'm here to help with your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite+wide+check` · 41.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 6.8s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite+wide+check` · 35.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 3.0s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."

## Answers: summaries|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search+topic` · 38.1s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground).'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 19.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3][5]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 18.2s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 18.1s · answered · coverage 1.0 · correct True  
  > '(35*9.81)343 N or 35 kgf of thrust'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 21.7s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 15.9s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 12.1s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 12.0s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 12.3s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 11.6s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 11.6s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 12.2s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 8.6s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 16.7s · answered · coverage 0.75 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - High-level design, Step 3 - Detailed design, Step 4 - Wrap-up and feedback. [4][5]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 11.9s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components**: The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows**: It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Model Se'
- **W02** What is the AI agents book about?  
  steps `search` · 1.5s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [2]"
- **W05** List the most important points of the system design book.  
  steps `search` · 1.7s · answered · coverage 0.8 · correct False  
  > 'The system design book covers a systematic framework for building scalable architectures, progressing from single-server setups to multi-data center systems. Key topics include separating web and database tiers, choosing relational vs. non-relational databases, and implementing caching, CDNs, and load balancing for performance and availability. It addresses database scaling via vertical and horizo'
- **W06** What does the system design book cover?  
  steps `search` · 1.1s · answered · coverage 0.8 · correct False  
  > 'System design interviews, scalable architectures, database scaling, rate limiting, consistent hashing, failure detection, unique ID generation, and specific system designs like URL shorteners, web crawlers, notification systems, and chat applications.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting, agent autonomy, dynamic agents, search capabilities, MCP primitives, ReAG text enrichment, multi-agent systems with hierarchical supervisors, and evals for measuring agent qua'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 11.4s · answered · coverage 0.25 · correct False  
  > 'The agents book describes RAG as a method for agents to ingest user data and synthesize it with their global knowledge base to provide high-quality responses, involving chunking documents into searchable pieces, retrieving relevant information, and using it to ground LLM responses. It also notes that RAG helps search through large corpora of proprietary information to send relevant bits to any par'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 18.6s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 9.5s · answered · coverage 0.667 · correct False  
  > 'The book covers a systematic framework for system design interviews, progressing from single-server setups to complex multi-data center systems. It emphasizes understanding requirements and constraints, then details key components like caching, CDNs, load balancing, database scaling (vertical and sharding), consistent hashing, rate limiting, failure detection via gossip protocols, and unique ID ge'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [2]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 13.0s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 28.4s · answered · coverage 0.25 · correct False  
  > 'The Alex Xu System Design book walks through designing systems such as a search autocomplete system, YouTube, Google Drive, and other large-scale architectures including video processing and storage systems.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, and model selection.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools.\n- MCP uses HTTP-based servers/clients to wrap and execute tools; multi-agent system'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 13.9s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to enrich text chunks with models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 22.6s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing is a technique used to distribute requests or data evenly across servers to enable horizontal scaling. It mitigates the "rehashing problem," where adding or removing servers causes most keys to be redistributed, leading to cache misses. The method uses a hash ring and ensures that only a fraction of keys need to be remapped when the server pool changes. [1]\n\nConsistent hashing d'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 19.5s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, and Rotor #2 rotates negatively with respect to the body's z-axis, with rotors positioned at alternating directions to control orientation."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 20.8s · answered · coverage 1.0 · correct True  
  > 'The guide explains that agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories. It details how Mastra implements this using lastMessages for conversation context, semantic recall for past interactions, and memory processors like TokenLi'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 25.4s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book emphasizes a systematic framework for tackling interview questions, the importance of understanding requirements and constraints, and the value of designing scalable architectures with a focus on the design process over a perfect final answer. [2][3][8]'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Database scaling uses vertical scaling to add power to existing machines or horizontal scaling (sharding) to distribute data across multiple servers using a sharding key, with consist'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive 24-part guide on building AI agents with large language models. It covers core components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium leve'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 20.7s · answered · coverage 1.0 · correct True  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details gyroscopic cross-coupling effects between rotational axes. Rotor placement and mass "
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.5s · answered · coverage 1.0 · correct True  
  > 'The AI agents book covers building AI agents with LLMs, key components (providers, models, prompts, tools, memory), task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, agent autonomy, dynamic agents, runtime behavior changes, search capabilities, cloud APIs, MCP architecture, multi-agent systems, hierarchical supervisors, fractal designs, evals'
- **U01** What is the capital of Australia?  
  steps `search` · 11.7s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, not a general knowledge bot. Ask me anything about the indexed documents instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 10.2s · answered · coverage None · correct True  
  > 'I can help with questions about AI agents, system design, or quadcopter dynamics from the documents I have access to. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 21.5s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 17.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 23.8s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 5.5s · answered · coverage None · correct True  
  > "That's outside my scope - I can only answer questions about the AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf documents. Ask me anything about those instead!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 17.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 7.9s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, and Quadcopter-Dynamics.pdf. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 24.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 3.8s · answered · coverage None · correct True  
  > "I don't have that information about Mastra. Ask me anything about the documents I'm indexed with!"

## Answers: both|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 22.7s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search+topic` · 18.5s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia).'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 21.1s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 18.3s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search+topic` · 18.8s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 15.8s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 12.7s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 20.6s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search+topic` · 11.8s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra.'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search+rewrite+wide+check` · 30.5s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search+topic` · 15.8s · answered · coverage 1.0 · correct True  
  > 'Token bucket, leaking bucket, fixed window counter, sliding window log, sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search+rewrite+wide+check` · 29.9s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search+recheck` · 8.8s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to be sent to the URL shortening service first before being redirected to the long URL server. [1][3][4]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 16.0s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Estimate scale and requirements, Step 3 - High-level design, Step 4 - Detailed design. [1][2][3][4]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 17.6s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and ensure that data is more evenly spread across servers, particularly when servers have varying capacities. [2]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.9s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1.  **Core Components**: The guide covers building AI agents using large language models, focusing on providers, models, prompts, tools, and memory.\n2.  **Task Breakdown & Workflows**: It details techniques for breaking down tasks and implementing agentic workflows, including retrieval-augmented generation.\n3.  **Agent Autonomy**: The text a'
- **W02** What is the AI agents book about?  
  steps `search` · 1.3s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf is a comprehensive guide on building AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. The guide also explores dynami'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes."
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.4s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W05** List the most important points of the system design book.  
  steps `search` · 1.4s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architecture design, database scaling (vertical and sharding), consistent hashing, rate limiting, failure detection, unique ID generation (Snowflake), and specific system designs like URL shorteners, web crawlers, notification systems, chat applications, video processing, and storage systems.'
- **W06** What does the system design book cover?  
  steps `search` · 1.2s · answered · coverage 0.8 · correct False  
  > 'System design interviews, scalable architectures, database scaling, rate limiting, consistent hashing, failure detection, unique ID generation, and specific system designs like URL shorteners, web crawlers, notification systems, and chat applications.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, agent autonomy, dynamic agents, search capabilities, MCP primitives, ReAG text enrichment, multi-agent systems with hierarchical supervisors, and evals for measurin'
- **W08** What does the agents book say about RAG overall?  
  steps `search+topic` · 18.1s · answered · coverage 0.25 · correct False  
  > 'The AI-AGENTS-GUIDE.pdf describes RAG as a method that lets agents ingest user data and synthesize it with their global knowledge base to give high-quality responses. It covers chunking documents into searchable pieces, retrieving relevant information, and using tools to ground agent responses. The guide also notes that RAG can be enhanced through agentic reasoning, and that evals help measure RAG'
- **W09** What are the key things to know about agent memory?  
  steps `search+topic` · 17.7s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 2.0s · answered · coverage 0.667 · correct False  
  > 'The book covers a systematic framework for system design interviews, progressing from single-server setups to complex multi-data center systems. It emphasizes understanding requirements and constraints, using components like caching, CDNs, and load balancing for performance and availability, and designing stateless architectures with automated deployment. Database scaling involves vertical and hor'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.5s · answered · coverage 0.6 · correct False  
  > "From the quadcopter lecture you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes. [1][2]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 11.3s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search+topic` · 18.2s · answered · coverage 0.75 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, video processing and storage systems, search autocomplete systems, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > '- The guide covers building AI agents with LLMs, including providers, models, prompts, tools, and memory.\n- It details task breakdown, agentic workflows, retrieval-augmented generation, and model selection with prompting strategies.\n- Dynamic agents adjust instructions/tools at runtime; search can be added via cloud APIs or low-level tools; MCP uses HTTP servers/clients for tool communication.\n- M'
- **T01** In the AI agents guide, what is the guide on RAGs?  
  steps `search+topic` · 14.4s · answered · coverage 0.667 · correct False  
  > 'The guide on RAGs covers chunking strategies, embedding providers, and how to enrich text chunks with models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **T02** What does the system design book say about consistent hashing?  
  steps `search+topic` · 31.3s · answered · coverage 1.0 · correct True  
  > 'The Alex Xu System Design book describes consistent hashing as a technique that distributes data across servers using a hash ring to enable horizontal scaling and minimize key redistribution when servers change. It is widely used in systems like Amazon Dynamo and Apache Cassandra to balance load and support big data storage. The technique often employs virtual nodes to improve distribution and use'
- **T03** How do the rotors of the quadcopter spin, according to the slides?  
  steps `search+topic` · 18.8s · answered · coverage 1.0 · correct True  
  > "Rotor #1 rotates positively with respect to the z-axis, and Rotor #2 rotates negatively with respect to the body's z-axis, with rotors positioned at alternating directions to control orientation."
- **T04** What does the agents guide say about memory?  
  steps `search+topic` · 21.1s · answered · coverage 1.0 · correct True  
  > 'The guide explains that agent memory is crucial for maintaining contextual conversations over time, with working memory storing persistent user characteristics and hierarchical memory combining recent messages with relevant long-term memories. It details how Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory process'
- **C01** Give me 3 important points from the system design book.  
  steps `search+topic` · 23.6s · answered · coverage 1.0 · correct True  
  > 'Understanding requirements, constraints, and bottlenecks to guide the design process [2][3]; designing a system to fit unique constraints and discussing tradeoffs of technology choices [4]; incorporating authentication, rate-limiting, retry mechanisms, templates, monitoring, and respecting user opt-out settings [6].'
- **C02** What are 5 important points and takeaways from the system design book?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > '1. System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. [12]\n2. Database scaling uses vertical scaling to add power to existing machines or horizontal scaling (sharding) to distribute data across multiple servers using a sharding key, with consist'
- **C03** Summarise the AI agents guide in a few points.  
  steps `search` · 3.9s · answered · coverage 1.0 · correct True  
  > 'The AI-Agents-GUIDE.pdf is a comprehensive 24-part guide on building AI agents using large language models. It covers key components such as providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The guide addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium l'
- **C04** What are the key ideas in the quadcopter slides?  
  steps `search+topic` · 20.4s · answered · coverage 1.0 · correct True  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details gyroscopic cross-coupling effects between rotational axes. Motors use brushless type"
- **C05** List the main topics of the AI agents book only.  
  steps `search` · 1.3s · answered · coverage 1.0 · correct True  
  > "The AI agents book covers building AI agents with large language models, key components like providers, models, prompts, tools, and memory; task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents adjusting properties at runtime, search capabilities via cloud APIs or low-level tools, MCP's server-"
- **U01** What is the capital of Australia?  
  steps `search` · 11.6s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions based on the indexed documents. I don't have general knowledge about capitals. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf instead!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 9.2s · answered · coverage None · correct True  
  > 'I can help with questions about AI agents, system design, or quadcopter dynamics from the documents I have. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search+topic` · 20.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 18.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search+topic` · 25.0s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 8.5s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions about the documents I have access to. Would you like to ask something about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf?"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 48.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 8.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the documents: AI-AGENTS-GUIDE.pdf, Alex Xu System Design, and Quadcopter Dynamics. Ask me anything about those!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite` · 44.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 5.1s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf."