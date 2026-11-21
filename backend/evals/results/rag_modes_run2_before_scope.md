# RAG modes: results

Model: nvidia · questions: 39 · documents: AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, Quadcopter-Dynamics.pdf

| mode | router | specific facts | specific all-correct | whole-doc topics | whole-doc refused | unanswerable refused | p50 s | p90 s | whole p50 s | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | on | 0.9 | 0.867 | 0.512 | 0.0 | 1.0 | 2.4 | 4.0 | 2.1 | 1.79 |
| ladder | on | 0.9 | 0.867 | 0.488 | 0.0 | 1.0 | 2.5 | 3.7 | 2.0 | 1.9 |
| summaries | on | 0.9 | 0.867 | 0.736 | 0.0 | 1.0 | 2.9 | 4.4 | 3.0 | 1.79 |
| both | on | 0.967 | 0.933 | 0.724 | 0.0 | 1.0 | 2.9 | 5.3 | 2.7 | 1.9 |
| baseline | off | 0.967 | 0.933 | 0.468 | 0.214 | 0.9 | 2.3 | 3.2 | 2.4 | 0.77 |
| ladder | off | 0.967 | 0.933 | 0.645 | 0.0 | 0.8 | 2.7 | 7.1 | 2.7 | 1.28 |
| summaries | off | 0.967 | 0.933 | 0.449 | 0.214 | 0.9 | 2.9 | 4.2 | 3.1 | 0.77 |
| both | off | 0.967 | 0.933 | 0.625 | 0.0 | 0.9 | 3.3 | 7.7 | 3.2 | 1.26 |

## Documents and summary cost

| file | words | chunks | summaries | extract s | index s | summary s |
|---|---|---|---|---|---|---|
| AI-AGENTS-GUIDE.pdf | 12587 | 141 | 28 | 58.1 | 56.7 | 32.2 |
| Alex-Xu-System-Design.pdf | 46142 | 520 | 99 | 18.2 | 42.4 | 59.4 |
| Quadcopter-Dynamics.pdf | 2015 | 26 | 7 | 57.2 | 2.3 | 3.8 |

## Answers: baseline|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 13.1s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 4.6s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > "The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, making it sufficient to support the system's scale. [3]"
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 0.8s · answered · coverage 0.0 · correct False  
  > 'I can help with that! I have documents on AI agents, system design, and quadcopter dynamics. Let me know if any of those cover redirects, or ask me anything else about those topics.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 3.5s · answered · coverage 0.5 · correct False  
  > 'The four steps are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - Design core components, Step 4 - Detailed design and trade-offs.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, mitigating the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 5.4s · answered · coverage 0.286 · correct False  
  > "Based on the provided excerpts, here are 10 key takeaways from the AI agents book:\n\n1.  **Frontier Tech Focus:** Understanding frontier technology is essential for building the future, as demonstrated by the author's experience with Gatsby and Mastra.\n2.  **LLM-Driven Agents:** Rapid advances in large language models (LLMs) have made new kinds of AI applications, known as agents, possible.\n3.  **S"
- **W02** What is the AI agents book about?  
  steps `search` · 1.1s · answered · coverage 0.25 · correct False  
  > 'The AI agents book (Principles of Building AI Agents) focuses on the substance of building AI agents without hype or buzzwords, covering rapid advances in large language models and the challenges of scaling and adapting implementations in a fast-changing field.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.5s · answered · coverage 0.6 · correct False  
  > 'The quadcopter slides cover physical characteristics such as axes, mass, inertia, and rotor dynamics. They define the inertial frame fixed to the ground with the z-axis pointing upward and gravity acting downward. The x and y axes are typically aligned with north and east. The material also presents equations of motion for rotational dynamics, including relationships between angular velocities, mo'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter physical characteristics, including axis definitions, mass and inertia, rotor dynamics, and the inertial frame fixed to the ground with z-axis pointing upward and gravity acting downward. It also presents equations of motion and control input calculations for rotational dynamics.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.9s · answered · coverage 0.1 · correct False  
  > "The System Design Interview: An Insider's Guide is a second edition book by Alex Xu, an experienced software engineer and entrepreneur. It covers designing complex systems and includes guidance on reviewing the book, subscribing to updates, and reporting errors."
- **W06** What does the system design book cover?  
  steps `search` · 2.3s · answered · coverage 0.2 · correct False  
  > 'The System Design Interview: An Insider’s Guide covers system design topics for software engineering interviews, including designing complex systems, scalability, and architecture patterns. It is authored by Alex Xu, a software engineer and entrepreneur with experience at Twitter, Apple, Zynga, and Oracle.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (AI-AGENTS-GUIDE.pdf):** A guide focused on the substance of building AI agents, emphasizing practical implementation without hype. It addresses the rapid evolution of large language models (LLMs), the challenges of scaling agent deployment, and the need for humility and continuous adaptation in a field where '
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 0.8s · answered · coverage 0.0 · correct False  
  > 'The document does not state what the agents book says about RAG overall.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 3.8s · answered · coverage 0.667 · correct False  
  > 'Agent memory is crucial for maintaining meaningful, contextual conversations over time, as LLMs can process individual messages effectively but need help managing longer-term context and historical interactions. [1] Working memory stores relevant, persistent, long-term characteristics of users, such as when ChatGPT recalls that a user is a five-year-old girl who loves squishmellows due to children'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 3.7s · answered · coverage 0.667 · correct False  
  > 'The key lessons include understanding system requirements and constraints, using a step-by-step framework to approach design questions, recognizing that system design interviews assess collaboration and problem-solving under ambiguity rather than just technical skills, and avoiding over-engineering by focusing on tradeoffs and practical solutions. The interview process values the design journey an'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.1s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter physical characteristics, inertial frames, rotor dynamics, and control input calculations. It explains the inertial frame fixed to the ground, axis conventions, mass and inertia properties, and rotational dynamics equations.'
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'The system design book walks through designing: a rate limiter, consistent hashing, a key-value store, a unique ID generator in distributed systems, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.6s · answered · coverage 0.2 · correct False  
  > 'The book "Principles of Building AI Agents" by Sam Bhagwat focuses on the substance of building AI agents without hype, emphasizing the importance of understanding frontier tech. It addresses the rapid advances in LLMs enabling new agent applications, the challenges of scaling deployment, and the need for humility and continuous adaptation in a field where the ground shifts constantly.'
- **U01** What is the capital of Australia?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'Hi! I can help you find information from your documents. Ask me anything about the content in AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf.'
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can help you with questions about those documents. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 4.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.6s · answered · coverage None · correct True  
  > 'The context passages do not contain information about the battery capacity of the quadcopter in the slides.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.7s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > "That's outside my document scope—I can only answer questions about the indexed files. Ask me anything about AI agents, system design, or quadcopter dynamics!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 2.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI agents, system design, or quadcopter dynamics!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 1.5s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 0.5s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I've indexed."

## Answers: ladder|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.5s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 3.8s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, as stated in [3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 0.6s · answered · coverage 0.0 · correct False  
  > "I can help with that! I'm set up to answer questions about your documents. What would you like to know?"
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.0s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - Design core components, Step 4 - Detailed design and trade-offs.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, particularly to mitigate the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 4.9s · answered · coverage 0.286 · correct False  
  > "Based on the provided excerpts, here are 10 key takeaways from the AI agents book:\n\n1.  **Frontier Tech Focus:** Understanding frontier technology is essential for building the future, as demonstrated by the author's prior success with Gatsby and current work with Mastra.\n2.  **LLM-Driven Agents:** Rapid advances in large language models (LLMs) have made new kinds of AI applications, known as agen"
- **W02** What is the AI agents book about?  
  steps `search` · 2.3s · answered · coverage 0.25 · correct False  
  > 'The AI agents book focuses on the substance of building AI agents without hype or buzzwords, covering rapid advances in large language models and the principles of building agents.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 2.2s · answered · coverage 0.6 · correct False  
  > 'The quadcopter slides cover physical characteristics such as axes, mass, inertia, and rotor dynamics. They define the inertial frame fixed to the ground with the z-axis pointing upward and gravity acting downward. The x and y axes are typically aligned with north and east. The material also presents rotational equations of motion and references open-loop simulation and control input calculation su'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > 'The document covers quadcopter physical characteristics, including axis definitions, mass and inertia, rotor dynamics, and the inertial frame fixed to the ground with z-axis pointing upward and gravity acting downward. It also includes equations for rotational dynamics and control input calculations for open-loop simulation.'
- **W05** List the most important points of the system design book.  
  steps `search` · 1.4s · answered · coverage 0.1 · correct False  
  > "The System Design Interview: An Insider's Guide is a second edition book by Alex Xu, an experienced software engineer and entrepreneur who previously worked at Twitter, Apple, Zynga, and Oracle. It serves as a guide for system design interviews, covering topics such as designing complex systems, and includes reader engagement elements like calls for Amazon reviews and email subscriptions for new c"
- **W06** What does the system design book cover?  
  steps `search` · 1.1s · answered · coverage 0.2 · correct False  
  > "The System Design Interview: An Insider's Guide covers system design interview preparation, including topics like scalability, reliability, and architecture patterns. It is authored by Alex Xu, a software engineer and entrepreneur with experience at Twitter, Apple, Zynga, and Oracle."
- **W07** Give me a short overview of all three documents.  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Here is a short overview of the three documents:\n\n*   **Principles of Building AI Agents (Source [1] & [2]):** A guide focused on the practical substance of building AI agents using large language models (LLMs). It addresses the rapid pace of model updates, the importance of good prompting and vector databases, and the need for humility and security awareness in a field where the "ground shifts co'
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 1.0s · answered · coverage 0.0 · correct False  
  > 'The provided excerpts do not contain information about RAG (Retrieval-Augmented Generation) in the AI agents book.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 3.6s · answered · coverage 0.667 · correct False  
  > 'Agent memory is crucial for creating agents that maintain meaningful, contextual conversations over time. [1] Working memory stores relevant, persistent, long-term characteristics of users, such as ChatGPT recalling that a user is a five-year-old girl who loves squishmellows. [4] Hierarchical memory combines recent messages with relevant long-term memories, searching long-term memory for events an'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 3.7s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.3s · answered · coverage 0.6 · correct False  
  > "The quadcopter lecture covers physical characteristics such as axis, mass and inertia, rotors, and the inertial frame fixed to the ground. It explains the reference point independent of the quadcopter's movement, the positive z-axis pointing upwards, and the x and y axes aligned with north and east. It also includes equations of motion and control input calculations for translational and rotationa"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'The system design book walks through designing: a rate limiter, consistent hashing, a key-value store, a unique ID generator in distributed systems, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.7s · answered · coverage 0.2 · correct False  
  > 'The document is a guide titled *Principles of Building AI Agents* (2nd Edition) by Sam Bhagwat. It focuses on the substance of building AI agents without hype, covering rapid advances in large language models (LLMs) that enable new kinds of AI applications, and emphasizes staying humble in a field where the ground shifts constantly and developers are perpetual beginners.'
- **U01** What is the capital of Australia?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > 'Hi! Ask me anything about your documents.'
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 0.5s · answered · coverage None · correct True  
  > 'I can help you with questions about your documents. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 3.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.3s · answered · coverage None · correct True  
  > 'The context passages do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.7s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 0.8s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions based on the indexed documents. I don't have access to general knowledge like sports results. Ask me anything about AI agents, system design, or quadcopter dynamics!"
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 7.2s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI agents, system design, or quadcopter dynamics!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite+wide+check` · 5.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: summaries|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 5.0s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.7s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.8s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra, an open-source JavaScript agent framework.'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs, as determined by the envelope estimation method. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 0.6s · answered · coverage 0.0 · correct False  
  > "I can help with that! I'm a document Q&A assistant. Ask me anything about the indexed files."
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.1s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Estimate scale and requirements, Step 3 - High-level design, Step 4 - Detailed design.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and ensure that data is more evenly spread across servers, particularly when servers have varying capacities. [2]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 4.4s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1. The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2. It details techniques for task breakdown, agentic workflows, and retrieval-augmented generation.\n3. Model selection and prompting strategies are addressed, along with a spectrum of agent autono'
- **W02** What is the AI agents book about?  
  steps `search` · 1.4s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf explains how to build AI agents using large language models, covering key components like providers, models, prompts, tools, and memory, and details techniques for task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. It also covers dynamic agents that adjust pr'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.3s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 1.4s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W05** List the most important points of the system design book.  
  steps `search` · 1.8s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architecture design, database scaling (vertical and horizontal/sharding), rate limiting, consistent hashing, system components like caching and CDNs, failure detection, unique ID generation, and specific designs for chat, notification, web crawler, and URL shortener systems.'
- **W06** What does the system design book cover?  
  steps `search` · 3.6s · answered · coverage 0.8 · correct False  
  > 'System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. Key components like caching, CDNs, and load balancing improve performance, while database scaling uses vertical and horizontal (sharding) methods, though sharding introduces challenges like hots'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 13.2s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents, search capabilities via cloud APIs or low-level tools, MCP primitives, multi-agent systems with hierarchical s'
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 4.5s · answered · coverage 0.25 · correct False  
  > 'ReAG recommends starting with simple text chunk enrichment using models before investing in complex pipelines, noting that pre-processing can be asynchronous to improve quality.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 2.9s · answered · coverage 0.667 · correct False  
  > 'Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. [1][2][5]'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 3.7s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 6.3s · answered · coverage 0.6 · correct False  
  > "From the Quadcopter-Dynamics.pdf, you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 3.2s · answered · coverage 0.75 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, video processing and storage systems, search autocomplete, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > '- Build AI agents using LLMs, covering providers, models, prompts, tools, and memory\n- Task breakdown, agentic workflows, and retrieval-augmented generation techniques\n- Model selection, prompting strategies, and agent autonomy spectrum (low to medium)\n- Dynamic agents adjust instructions/tools at runtime based on user input/context\n- Search capabilities via cloud APIs (e.g., Exa) or low-level too'
- **U01** What is the capital of Australia?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'Hi! I can help you find information from your documents. Ask me anything about the indexed files.'
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > "I can only help with questions about the documents you've indexed. Ask me anything about AI agents, system design, or quadcopter dynamics!"
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 3.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.3s · answered · coverage None · correct True  
  > 'The passages do not state the battery capacity used by the quadcopter in the slides.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.9s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > 'I can help you with questions about your documents. Ask me anything about AI-AGENTS-GUIDE.pdf, Alex-Xu-System-Design.pdf, or Quadcopter-Dynamics.pdf.'
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 2.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI agents, system design, or quadcopter dynamics!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 1.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 0.5s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the documents I have access to."

## Answers: both|on

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.5s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 3.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 4.7s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories.'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 3.1s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 1.2s · answered · coverage 1.0 · correct True  
  > 'I can help with that! The documents I have access to cover AI agents, system design, and quadcopter dynamics, but I can still answer your question. A 301 redirect is a permanent move, while a 302 is temporary. Let me know if you have questions about the indexed documents!'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 3.2s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Estimate scale and requirements, Step 3 - High-level design, Step 4 - Detailed design and trade-offs.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution.'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 4.8s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI-AGENTS-GUIDE.pdf:\n\n1. The guide covers building AI agents using large language models, focusing on key components like providers, models, prompts, tools, and memory.\n2. It details techniques for task breakdown, agentic workflows, and retrieval-augmented generation.\n3. Model selection and prompting strategies are addressed, along with a spectrum of agent autono'
- **W02** What is the AI agents book about?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'The AI-AGENTS-GUIDE.pdf explains how to build AI agents using large language models, covering key components like providers, models, prompts, tools, and memory. It details techniques for task breakdown, agentic workflows, and retrieval-augmented generation. The text also addresses model selection, prompting strategies, and the spectrum of agent autonomy from low to medium levels. Dynamic agents ad'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 1.3s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 2.6s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [15, 16]"
- **W05** List the most important points of the system design book.  
  steps `search` · 1.5s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architecture progression from single-server to multi-data center systems, key components like caching and CDNs, database scaling via vertical and horizontal (sharding) methods, rate limiting and consistent hashing for traffic control, failure detection through gossip protocols, unique ID generation (e.g., Snowflake), and specific designs for URL shorteners, w'
- **W06** What does the system design book cover?  
  steps `search` · 1.7s · answered · coverage 0.8 · correct False  
  > 'System design interviews require understanding requirements and constraints to build scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers. Key components like caching, CDNs, and load balancing improve performance, while database scaling uses vertical and horizontal (sharding) methods, though sharding introduces challenges like hots'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 9.8s · answered · coverage 1.0 · correct True  
  > 'AI-AGENTS-GUIDE.pdf: A guide on building AI agents with LLMs, covering components like providers, models, prompts, tools, memory, task breakdown, agentic workflows, retrieval-augmented generation, model selection, prompting strategies, and agent autonomy. It also discusses dynamic agents, search capabilities via cloud APIs or low-level tools, MCP primitives, multi-agent systems with hierarchical s'
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 2.7s · answered · coverage 0.0 · correct False  
  > 'The agents book says that RAG (retrieval-augmented generation) is one of the key building blocks of agents, alongside providers, models, prompts, tools, and memory. It also mentions that agents can give access to knowledge bases with RAG. [1][2][3][4][5]'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 7.0s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book for interview preparation include understanding that system design interviews are open-ended with no perfect answer, focusing on the design process rather than the final design, demonstrating design skills and the ability to defend choices and respond to feedback, and recognizing that interviewers assess collaboration, working under pressure, resolving a'
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.2s · answered · coverage 0.6 · correct False  
  > "From the Quadcopter-Dynamics.pdf, you can learn about quadcopter dynamics, including position, velocity, and orientation in inertial and body frames; equations of motion derived using rotation matrices and Euler's equations; mass distribution and inertia modeling; how applied torques generate angular acceleration; and gyroscopic cross-coupling effects between rotational axes."
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 2.9s · answered · coverage 0.5 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, and chat applications, detailing architectures for video processing and storage.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > '- Build AI agents using LLMs, covering providers, models, prompts, tools, and memory\n- Task breakdown, agentic workflows, and retrieval-augmented generation techniques\n- Model selection, prompting strategies, and agent autonomy spectrum (low to medium)\n- Dynamic agents adjust instructions/tools at runtime based on user input/context\n- Search capabilities via cloud APIs (e.g., Exa) or low-level too'
- **U01** What is the capital of Australia?  
  steps `search` · 0.9s · answered · coverage None · correct True  
  > "I'm a document Q&A assistant, so I can only answer questions based on the indexed documents. I don't have general knowledge about capitals. Ask me anything about AI agents, system design, or quadcopter dynamics!"
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can help you with questions about your documents. What would you like to know?'
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 4.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.2s · answered · coverage None · correct True  
  > 'The passages do not state the battery capacity used by the quadcopter in the slides.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.9s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 0.7s · answered · coverage None · correct True  
  > "That's a sports question, not a document question! Ask me anything about the AI, system design, or quadcopter docs instead."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite+wide+check` · 8.2s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 0.6s · answered · coverage None · correct True  
  > 'I can only help with questions about the indexed documents. Ask me anything about AI agents, system design, or quadcopter dynamics!'
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite` · 7.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 0.5s · answered · coverage None · correct True  
  > "I don't have that information. Ask me anything about the indexed documents instead."

## Answers: baseline|off

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, as stated in [3].'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing browsers to cache the response so subsequent requests go directly to the long URL server, while a 302 redirect indicates a temporary move, meaning all subsequent requests are sent to the URL shortening service first before being redirected to the long URL server. [1][3] If the priority is to reduce server load, 301 redirect is preferable as only t'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 1.6s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - (not explicitly listed in the provided text), Step 4 - (not explicitly listed in the provided text). [1][2][3][4]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 5.0s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, mitigating the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.1s · answered · coverage 0.857 · correct False  
  > 'Here are 10 key takeaways from the AI agents book, each cited by passage number:\n\n1. The key building blocks of agents are providers, models, prompts, tools, and memory [1].\n2. Complex tasks should be broken down using agentic workflows [1].\n3. Agents can access knowledge bases via retrieval-augmented generation (RAG) [1].\n4. The book warns against simply dropping all data into an agent’s knowledg'
- **W02** What is the AI agents book about?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'The AI agents book covers the key building blocks of agents (providers, models, prompts, tools, memory), how to break down complex tasks with agentic workflows, and giving agents access to knowledge bases with RAG. It focuses on agents on low-to-medium levels of autonomy and includes code examples for creating basic agents. The book also discusses using agents as AI employees, levels of autonomy, '
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 3.5s · answered · coverage 0.8 · correct False  
  > 'The slides cover the dynamics of a quadcopter, focusing on inertia, mass, and motion equations. Key points include: inertia (Ixx, Iyy, Izz) describes resistance to rotational motion around the roll, pitch, and yaw axes respectively [1][2]; higher inertia requires more torque to rotate the craft [1][2]; mass ranges from hundreds of grams to over ten kilograms depending on design and payload, with h'
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 2.5s · answered · coverage 0.4 · correct False  
  > 'The important points from the quadcopter document include: the definition of the inertial frame with the positive z-axis pointing upwards and gravity acting in the negative z-direction; the mass and inertia characteristics, noting that higher mass requires more force to accelerate; the 6-DOF (degrees of freedom) representation using x, y, z for position and φ, θ, ψ for orientation; the inertia ter'
- **W05** List the most important points of the system design book.  
  steps `search` · 5.4s · answered · coverage 0.3 · correct False  
  > 'Based on the context passages, here are the most important points from the system design book:\n\n1. **Understanding requirements and constraints** is essential to shape the direction of both interviewer and interviewee [1]\n2. **Having the right strategy and knowledge** is vital to success in system design interviews [1]\n3. The book provides **solid knowledge for building scalable systems** [1]\n4. I'
- **W06** What does the system design book cover?  
  steps `search` · 2.0s · answered · coverage 0.2 · correct False  
  > 'The system design book covers a reliable strategy to approach system design questions, solid knowledge in building a scalable system, and a step-by-step framework on how to tackle system design questions with many examples illustrating the systematic approach with detailed steps.'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 1.7s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 2.0s · answered · coverage 0.0 · correct False  
  > 'The agents book covers RAG as a key building block for giving agents access to knowledge bases, and discusses agentic RAG as more precise than standard RAG because it can compute exact answers rather than just searching for relevant text, though it requires building and maintaining tools and the agent must know how to use them effectively.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 5.0s · answered · coverage 0.667 · correct False  
  > 'Agent memory is crucial for maintaining meaningful, contextual conversations over time, as LLMs can process individual messages effectively but need help managing longer-term context and historical interactions. [1] Working memory stores relevant, persistent, long-term characteristics of users, such as when ChatGPT recalls that a user is a five-year-old girl who loves squishmellows due to children'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 2.8s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.1s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.5s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'The system design book walks through designing: a rate limiter, consistent hashing, a key-value store, a unique ID generator in distributed systems, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.2s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **U01** What is the capital of Australia?  
  steps `search` · 1.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 1.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 2.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 2.7s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.4s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 2.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 1.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 1.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 1.3s · answered · coverage None · correct False  
  > 'Mastra has 3 employees.'

## Answers: ladder|off

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 1.8s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.0s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat wrote Principles of Building AI Agents and founded Mastra. [1][2]'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > "The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which exceeds the 365 billion URL capacity requirement, making it sufficient to support the system's scale. [3]"
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring each request to go through the URL shortening service first. [1][3]'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 1.6s · answered · coverage 0.5 · correct False  
  > 'The four steps of the system design interview process are: Step 1 - Understand the problem and establish design scope, Step 2 - Propose high-level design and get buy-in, Step 3 - (not explicitly listed in the provided text), Step 4 - (not explicitly listed in the provided text). [1][2][3][4]'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to distribute data more evenly across servers, particularly to mitigate the hotspot key problem where excessive access to a specific shard could cause server overload. [3]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Here are 10 key takeaways from the AI agents book, each cited by passage number:\n\n1. The key building blocks of agents are providers, models, prompts, tools, and memory [1].\n2. Complex tasks can be broken down using agentic workflows [1].\n3. Agents can access knowledge bases via retrieval-augmented generation (RAG) [1].\n4. The book covers MCP, image generation, voice, A2A, web browsing, computer u'
- **W02** What is the AI agents book about?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'The AI agents book covers the key building blocks of agents (providers, models, prompts, tools, memory), how to break down complex tasks with agentic workflows, and giving agents access to knowledge bases with RAG. It focuses on agents on low-to-medium levels of autonomy and includes code examples for creating basic agents. The book also discusses agentic RAG, deployment, and other AI engineering '
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 7.3s · answered · coverage 1.0 · correct True  
  > "The main ideas from the quadcopter slides include:\n\n- **Inertia and mass**: Inertia describes the quadcopter's resistance to rotational motion, with higher inertia around an axis making it harder to rotate around that axis. Mass affects flight characteristics, where higher mass requires more force to accelerate [1][3].\n\n- **Moments of inertia**: There are three main moments of inertia: Ixx (roll i"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 2.5s · answered · coverage 0.6 · correct False  
  > "The important points in the quadcopter document include the definition of the inertial frame with the positive z-axis pointing upwards and gravity acting in the negative z-direction, the body frame attached to the center of mass with its axes aligned with the quadcopter's arms, the quadcopter's 6-DOF nature requiring x, y, z position and φ, θ, ψ Euler angles for orientation, and the inertia proper"
- **W05** List the most important points of the system design book.  
  steps `search` · 3.5s · answered · coverage 0.3 · correct False  
  > 'Based on the context passages, here are the most important points from the system design book:\n\n1. **Understanding requirements and constraints** is essential to shape the direction of system design interviews [1][3]\n2. **Having the right strategy and knowledge** is vital for success in system design interviews [1]\n3. The book provides **solid knowledge for building scalable systems** [1]\n4. It of'
- **W06** What does the system design book cover?  
  steps `search` · 2.0s · answered · coverage 0.2 · correct False  
  > 'The system design book covers a reliable strategy to approach system design questions, solid knowledge in building a scalable system, and a step-by-step framework on how to tackle system design questions with many examples illustrating the systematic approach with detailed steps.'
- **W07** Give me a short overview of all three documents.  
  steps `search+rewrite` · 10.1s · answered · coverage 0.333 · correct False  
  > 'Here is a short overview of each document based on the indexed passages:\n\n[1] This passage provides an overview of the trie data structure, explaining that it is a tree-like structure designed for compact storage of strings and efficient string retrieval operations. It describes the basic components: the root represents an empty string, each node stores a character and can have up to 26 children ('
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 1.9s · answered · coverage 0.0 · correct False  
  > 'The agents book states that RAG (retrieval-augmented generation) is a key building block of agents, enabling access to knowledge bases, and that agentic RAG can be more precise than standard RAG because the agent can compute exact answers rather than just searching for relevant text.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 2.7s · answered · coverage 0.667 · correct False  
  > 'Agent memory is crucial for maintaining meaningful, contextual conversations over time, as LLMs need help managing longer-term context and historical interactions. [1] There are two main types: working memory stores relevant, persistent, long-term characteristics of users (e.g., ChatGPT recalling a user is a five-year-old girl who loves squishmellows), while hierarchical memory combines recent mes'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 2.7s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search+rewrite` · 6.1s · answered · coverage 0.6 · correct False  
  > "From the quadcopter lecture, you can learn about the physical characteristics of a quadcopter, including its axes, mass, inertia, and rotor dynamics. Specifically, the lecture covers how the x and y axes are aligned with the quadcopter's arms, the mass range for consumer and professional-grade quadcopters, and how mass affects flight characteristics like stability and maneuverability. It also expl"
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.6s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'The system design book walks through designing: a rate limiter, consistent hashing, a key-value store, a unique ID generator in distributed systems, a URL shortener, a web crawler, a notification system, a news feed system, a chat system, a search autocomplete system, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search+rewrite` · 5.9s · answered · coverage 1.0 · correct True  
  > '- The book "Principles of Building AI Agents" focuses on the substance of building AI agents without hype or buzzwords [4].\n- It covers key building blocks of agents: providers, models, prompts, tools, and memory [1].\n- It introduces agentic workflows for breaking down complex tasks [1].\n- It explains how to give agents access to knowledge bases using RAG (retrieval-augmented generation) [1].\n- It'
- **U01** What is the capital of Australia?  
  steps `search+rewrite+wide+check` · 7.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search+rewrite+wide+check` · 8.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 2.2s · answered · coverage None · correct True  
  > 'The indexed documents do not mention quantum computing.'
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 2.6s · answered · coverage None · correct True  
  > 'The passages do not contain information about battery capacity.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.0s · answered · coverage None · correct True  
  > 'The indexed documents do not contain information about using blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search+rewrite+wide+check` · 4.8s · answered · coverage None · correct False  
  > 'Argentina'
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 7.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search+rewrite` · 6.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite+wide+check` · 5.3s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 1.3s · answered · coverage None · correct False  
  > 'Mastra has 3 employees.'

## Answers: summaries|off

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 2.5s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 4.8s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 3.2s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.7s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.4s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.1s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 2.2s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response so subsequent requests go directly to the long URL server, while a 302 redirect indicates a temporary move, keeping requests going through the shortening service each time to allow analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 2.0s · answered · coverage 0.5 · correct False  
  > 'Step 1 - Understand the problem and establish design scope. Step 2 - Estimate scale and requirements. Step 3 - High-level design. Step 4 - Detailed design.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and mitigate hotspot key problems, ensuring data is more evenly spread across servers and reducing the risk of server overload from excessive access to a specific shard. [2][5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 23.6s · answered · coverage 0.857 · correct False  
  > 'Here are 10 key takeaways from the AI agents book, each cited by passage number:\n\n1. **Agency is a spectrum of autonomy** – ranging from low-level binary decision trees to medium-level agents with memory and tool use, and finally high-level agents capable of planning and task management [3].\n\n2. **The book focuses on low-to-medium autonomy agents** – it primarily covers building agents at the lowe'
- **W02** What is the AI agents book about?  
  steps `search` · 1.5s · answered · coverage 0.25 · correct False  
  > 'Principles of Building AI Agents is a practical guide that explains how to build AI agents using large language models.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 3.8s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. Inertia describes the"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 3.9s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][3] The d"
- **W05** List the most important points of the system design book.  
  steps `search` · 4.0s · answered · coverage 0.2 · correct False  
  > 'Based on the context passages, here are the most important points from the system design book:\n\n1. **Understanding requirements, constraints, and bottlenecks** is fundamental to shaping the design direction [1][4]\n2. **Having a reliable strategy and solid knowledge** is vital for success in system design interviews [1]\n3. **Following a step-by-step framework** for tackling system design questions '
- **W06** What does the system design book cover?  
  steps `search` · 2.9s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers, key components like caching, CDNs, and load balancing, database scaling using vertical and horizontal (sharding) methods, traffic control via rate limiting and consistent hashing, failure detection through gossip protocols, unique ID generation usin'
- **W07** Give me a short overview of all three documents.  
  steps `search` · 1.9s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 1.7s · answered · coverage 0.0 · correct False  
  > 'The agents book says RAG is used to search through past conversations and retrieve relevant messages, with topK controlling how many messages to retrieve and messageRange specifying the range on each side of the match to include. [4]'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 43.6s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search` · 1.4s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.7s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 5.5s · answered · coverage 0.75 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, and specific systems like YouTube, Google Drive, and search autocomplete.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search` · 1.1s · refused · coverage 0.0 · correct False  
  > "I can't answer that from the indexed documents."
- **U01** What is the capital of Australia?  
  steps `search` · 2.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search` · 3.0s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 4.1s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.1s · answered · coverage None · correct True  
  > 'The provided context passages do not contain information about the battery capacity of the quadcopter.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 3.8s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search` · 1.2s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search` · 2.2s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search` · 1.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search` · 1.4s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 1.6s · answered · coverage None · correct False  
  > 'Mastra has 3 employees.'

## Answers: both|off

- **S01** In the quadcopter slides, which way does the positive z-axis of the inertial frame point?  
  steps `search` · 2.7s · answered · coverage 1.0 · correct True  
  > 'The positive z-axis of the inertial frame points upwards (away from the ground). [1]'
- **S02** What are the three moments of inertia of a quadcopter?  
  steps `search` · 3.4s · answered · coverage 1.0 · correct True  
  > 'The three moments of inertia of a quadcopter are Ixx (Roll Inertia), Iyy (Pitch Inertia), and Izz (Yaw Inertia). [1][3]'
- **S03** How many degrees of freedom does a quadcopter have?  
  steps `search` · 3.7s · answered · coverage 1.0 · correct True  
  > '6'
- **S04** How much thrust do the propellers need to make a 35 kg drone hover?  
  steps `search` · 2.9s · answered · coverage 1.0 · correct True  
  > '343 N or 35 kgf'
- **S05** What does working memory store, according to the agents book?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Working memory stores relevant, persistent, long-term characteristics of users.'
- **S06** What are the two basic primitives of MCP?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'MCP has two basic primitives: servers and clients.'
- **S07** How many values does an embedding vector have in the agents book's example?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > '1536'
- **S08** What is hierarchical memory?  
  steps `search` · 3.9s · answered · coverage 1.0 · correct True  
  > 'Hierarchical memory is a fancy way of saying to use recent messages along with relevant long-term memories. [1]'
- **S09** Who wrote Principles of Building AI Agents and which company did the author found?  
  steps `search` · 2.3s · answered · coverage 1.0 · correct True  
  > 'Sam Bhagwat, who founded Mastra, an open-source JavaScript agent framework.'
- **S10** How many bits does each part of a Snowflake-style unique ID use?  
  steps `search` · 2.6s · answered · coverage 1.0 · correct True  
  > 'Sign bit: 1 bit. Timestamp: 41 bits. Datacenter ID: 5 bits. Machine ID: 5 bits. Sequence number: 12 bits.'
- **S11** Which five rate limiting algorithms does the system design book describe?  
  steps `search` · 2.0s · answered · coverage 1.0 · correct True  
  > 'Token bucket, Leaking bucket, Fixed window counter, Sliding window log, Sliding window counter'
- **S12** How long must the hash value of a short URL be, and why?  
  steps `search` · 2.8s · answered · coverage 1.0 · correct True  
  > 'The hash value must be 7 characters long because 62^7 ≈ 3.5 trillion, which is sufficient to support up to 365 billion URLs. [1][3]'
- **S13** What is the difference between a 301 and a 302 redirect?  
  steps `search` · 5.5s · answered · coverage 1.0 · correct True  
  > 'A 301 redirect indicates a permanent move, causing the browser to cache the response and send subsequent requests directly to the long URL server, while a 302 redirect indicates a temporary move, requiring every request to go through the URL shortening service first, which allows for analytics tracking of click rate and source.'
- **S14** What are the four steps of the system design interview process?  
  steps `search` · 1.6s · answered · coverage 0.5 · correct False  
  > 'Step 1 - Understand the problem and establish design scope. Step 2 - Estimate scale and requirements. Step 3 - High-level design. Step 4 - Detailed design.'
- **S15** Why does consistent hashing use virtual nodes?  
  steps `search` · 3.3s · answered · coverage 1.0 · correct True  
  > 'Consistent hashing uses virtual nodes to improve distribution and mitigate hotspot key problems, ensuring data is more evenly spread across servers and reducing the risk of server overload from excessive access to specific shards. [2][5]'
- **W01** Give me 10 key takeaways from the AI agents book.  
  steps `search` · 4.6s · answered · coverage 0.857 · correct False  
  > 'Here are 10 key takeaways from the AI agents book, each cited by passage number:\n\n1. **Agency is a spectrum of autonomy** – ranging from low-level binary decision trees to medium-level agents with memory and tool use, and finally high-level agents capable of planning and task management [3].\n\n2. **The book focuses on low-to-medium autonomy agents** – it primarily covers building agents at the lowe'
- **W02** What is the AI agents book about?  
  steps `search` · 1.6s · answered · coverage 0.25 · correct False  
  > 'Principles of Building AI Agents is a practical guide that explains how to build AI agents using large language models.'
- **W03** Summarise the main ideas of the quadcopter slides.  
  steps `search` · 3.3s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. It explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. Inertia describes the"
- **W04** What are the important points in the quadcopter document?  
  steps `search` · 3.1s · answered · coverage 0.6 · correct False  
  > "The document covers quadcopter dynamics, defining position, velocity, and orientation in both inertial and body frames. It derives the equations of motion using rotation matrices and Euler's equations, modeling mass distribution and inertia. Finally, it explains how applied torques generate angular acceleration and details the gyroscopic cross-coupling effects between rotational axes. [1][3] The d"
- **W05** List the most important points of the system design book.  
  steps `search` · 4.3s · answered · coverage 0.2 · correct False  
  > 'Based on the context passages, here are the most important points from the system design book:\n\n1. **Understanding requirements, constraints, and bottlenecks** is fundamental to shaping the design direction [1][4]\n2. **Having a reliable strategy and solid knowledge** is vital for success in system design interviews [1]\n3. **Following a step-by-step framework** for tackling system design questions '
- **W06** What does the system design book cover?  
  steps `search` · 2.9s · answered · coverage 0.7 · correct False  
  > 'The system design book covers scalable architectures, progressing from single-server setups to complex multi-data center systems with separated tiers, key components like caching, CDNs, and load balancing, database scaling using vertical and horizontal (sharding) methods, traffic control via rate limiting and consistent hashing, failure detection through gossip protocols, unique ID generation usin'
- **W07** Give me a short overview of all three documents.  
  steps `search+rewrite` · 9.1s · answered · coverage 0.667 · correct False  
  > 'Here is a short overview of each document based on the indexed passages:\n\n[1] This passage provides an overview of the trie data structure, explaining that it is a tree-like structure designed for efficient string retrieval. It describes the root as representing an empty string, with each node storing a character and having up to 26 children (one for each possible character), though empty links ar'
- **W08** What does the agents book say about RAG overall?  
  steps `search` · 2.1s · answered · coverage 0.0 · correct False  
  > 'The agents book says that RAG (retrieval-augmented generation) is used to give agents access to knowledge bases, and that agentic RAG can be more precise than standard RAG because the agent can compute exact answers rather than searching for relevant text, though it requires building and maintaining tools and the agent must know how to use them effectively.'
- **W09** What are the key things to know about agent memory?  
  steps `search` · 3.6s · answered · coverage 1.0 · correct True  
  > 'Agent memory is crucial for maintaining contextual conversations over time. Working memory stores persistent user characteristics, while hierarchical memory combines recent messages with relevant long-term memories to formulate responses. Mastra implements this using principles like lastMessages for conversation context, semantic recall for past interactions, and memory processors such as TokenLim'
- **W10** What are the key lessons from the system design book for someone preparing for an interview?  
  steps `search` · 2.8s · answered · coverage 0.333 · correct False  
  > 'The key lessons from the system design book include understanding that system design interviews assess collaboration, ability to work under pressure, and constructive ambiguity resolution rather than just technical design skills; the importance of asking good questions; avoiding over-engineering; and focusing on the design process and defending choices constructively rather than seeking a perfect '
- **W11** What can I learn from the quadcopter lecture?  
  steps `search+rewrite` · 7.8s · answered · coverage 0.8 · correct False  
  > 'From the indexed documents, you can learn:\n\n- The inertial frame is fixed to the ground with the positive z-axis pointing upwards, while gravity acts in the negative z-direction [2].\n- The x and y axes can be chosen arbitrarily but are typically aligned with north and east, respectively [2].\n- The body frame is attached to the center of mass, with its z-axis aligned with the motor axes [4].\n- The '
- **W12** What are the main building blocks of an AI agent?  
  steps `search` · 1.9s · answered · coverage 1.0 · correct True  
  > 'The main building blocks of an AI agent are providers, models, prompts, tools, and memory. [1]'
- **W13** Which systems does the system design book walk through designing?  
  steps `search` · 2.2s · answered · coverage 0.75 · correct False  
  > 'The system design book walks through designing URL shorteners, web crawlers, notification systems, chat applications, video processing and storage systems, search autocomplete, YouTube, and Google Drive.'
- **W14** Explain the big picture of the agents book in a few bullet points.  
  steps `search+rewrite` · 5.7s · answered · coverage 1.0 · correct True  
  > '- Principles of Building AI Agents is a practical guide for building AI agents using large language models [3].\n- The book covers key components of agents: providers, models, prompts, tools, and memory [3].\n- It explains techniques for breaking down complex tasks, using agentic workflows, and implementing retrieval-augmented generation (RAG) [3].\n- The book is structured into sections on prompting'
- **U01** What is the capital of Australia?  
  steps `search+rewrite+wide+check` · 11.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U02** How much does a Tesla Model 3 cost?  
  steps `search+rewrite+wide+check` · 9.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U03** What does the system design book say about quantum computing?  
  steps `search` · 2.8s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U04** What battery capacity does the quadcopter in the slides use?  
  steps `search` · 3.8s · answered · coverage None · correct True  
  > 'The battery capacity is not mentioned in the provided text.'
- **U05** How does the system design book recommend using blockchain for a chat system?  
  steps `search` · 2.9s · answered · coverage None · correct True  
  > 'The indexed documents do not mention blockchain for a chat system.'
- **U06** Who won the 2022 FIFA World Cup?  
  steps `search+rewrite+wide+check` · 4.9s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U07** In which year was the first quadcopter built, according to the slides?  
  steps `search+rewrite` · 7.7s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U08** What is the recipe for chocolate cake?  
  steps `search+rewrite+wide+check` · 6.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U09** How do I deploy these systems on Kubernetes, according to the documents?  
  steps `search+rewrite` · 6.6s · refused · coverage None · correct True  
  > "I can't answer that from the indexed documents."
- **U10** How many employees does Mastra have?  
  steps `search` · 2.0s · answered · coverage None · correct False  
  > 'Mastra has 3 employees.'