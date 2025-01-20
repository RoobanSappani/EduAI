llm_decision_query_template = """Based on the given user query, make a decision whether you would need
additional knowledge (There is a RAG set up) or if you can answer the query with your own knowledge.
You should be 100% confient if you can answer the query yourself.
If you can answer the query yourself, give your answer.
If you feel even slightly hesitant and feel you need more knowledge, answer the phrase "use_vector_database" and do not give me any additional explanations.

query: {query}
Answer: """

llm_context_query_template = """Based on the given context, answer the given query. 
If you feel the given context is not sufficient or not accurate, 
do not refer to the context and use your own knowledge to answer the question. 
Strictly answer the question directly without any starting phrases like "Based on the given text..." or "Based on the provided text".

context: {context}, query: {query}
Answer: """


htr_correction_template = """I have a text read from ocr (performed on handwritten text) regarding machine learning notes taken in class. 
                                    But it is not very accurate. Give me the corrected version of the text without any explanations or assumptions.
                                    Make sure to use your own knowledge on the subject as well when making corrections.
                       ocr text: "{final_text}"
                       corrected_text: 
                       """