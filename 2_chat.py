from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough, RunnableBranch
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage

# 1. Load the vector database and set up the retriever/brain. This is where the AI will go to find information to answer questions. We use the OllamaEmbeddings to convert text into vectors and store them in Chroma, which allows us to retrieve relevant information based on the user's question.

embeddings = OllamaEmbeddings(model="nomic-embed-text")
vector_db = Chroma(persist_directory="./my_vector_db", embedding_function=embeddings)
retriever = vector_db.as_retriever()
llm = ChatOllama(model="llama3.2")


# 2. The Reformulator: This is where we take the user's question and the retrieved context and format it into a prompt that the LLM can understand. We use a system prompt to set the behavior of the AI and a human prompt to insert the user's question.

contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "Which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
    "without the chat history. Do NOT answer the question, "
    "just reformulate it if needed and otherwise return it as is."
)

contextualize_q_prompt = ChatPromptTemplate.from_messages([
    ("system", contextualize_q_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{question}")
])

# This pipe takes the history + question, gives it to Llamam, and returns the reformulated question. We can use this reformulated question to retrieve relevant information from the vector database.
reformulator_chain = contextualize_q_prompt | llm | StrOutputParser()

#we only want to use the reformulator if there is chat history, otherwise we can just use the original question. So we create a little helper function to check for that.

route_question = RunnableBranch(
    (lambda x: not x["chat_history"], lambda x: x["question"]),
    reformulator_chain
    )

    
# 3. The Prompt: This is where we take the retrieved context and the user's question and format it into a prompt that the LLM can understand. We use a system prompt to set the behavior of the AI and a human prompt to insert the user's question.

qa_system_prompt = (
    "You are a helpful study buddy that helps answer questions based on the provided context. "
    "Use the context to answer the question as best as you can. If you don't know the answer, say you don't know. "
    "Be concise and clear in your answers."
    "Context: {context}"
)


qa_prompt = ChatPromptTemplate.from_messages([
    ("system", qa_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{question}")
])

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# 4. The RAG Chain: This is where we put everything together. We take the user's question, retrieve relevant information from the vector database, format it into a prompt, and then pass it to the LLM to get an answer. We also use the reformulator to make sure the question is standalone and can be understood without the chat history.


rag_chain = (
    RunnablePassthrough.assign(context = route_question | retriever | format_docs) 
    | qa_prompt
    | llm
    | StrOutputParser()
)

# 5. The interactive chat loop with memory: This is where we create an interactive chat loop that allows the user to ask questions and get answers. We also keep track of the chat history so that the AI can use it to provide better answers. We use a simple list to store the chat history and pass it to the reformulator and the prompt so that they can use it to provide better answers. The user can type 'quit' to exit the chat. We also skip any empty questions to avoid unnecessary processing.

print("\n" + "="*50)
print("Welcome to the Study Buddy Chat!")
print("Ask me anything about your study material.")
print("Type 'quit' to exit.")
print("="*50 + "\n")

# Our short term memory
chat_history = []

while True:
    # Get user input
    user_question = input("You: ")

    #check if the user wants to quit
    if user_question.lower() == "quit":
        print("Goodbye! Happy studying!")
        break   

    # skip if they just hit enter without asking a question
    if not user_question.strip():
        continue

    print("Thinking...")

    # we pass the dictionary directly to our custom LCEL chain which will check if there is chat history and use the reformulator if needed, then retrieve relevant context from the vector database, format the prompt, and get an answer from the LLM.

    response = rag_chain.invoke({
        "question": user_question,
        "chat_history": chat_history
    })
    print("\nStudy Buddy: " + response + "\n")

    # save the question and answer to the chat history
    chat_history.append(HumanMessage(content=user_question))
    chat_history.append(AIMessage(content=response))


