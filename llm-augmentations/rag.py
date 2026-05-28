from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

# # Load PDF
# loader = PyPDFLoader("information.pdf")
# pages = loader.load()

# # Split into chunks
# splitter = RecursiveCharacterTextSplitter(
#     chunk_size=500,
#     chunk_overlap=50
# )
# documents = splitter.split_documents(pages)


documents = [
    Document(
        page_content="Password issues are common. To reset your password go "
        "to Settings > Security > Reset Password. Enter your email and follow "
        "the link sent to you.",
        metadata={"topic": "password"},
    ),
    Document(
        page_content="Wifi connection issues are usually caused by router problems. "
        "Fix by restarting your router, forgetting the network and reconnecting, and "
        "checking if other devices can connect.",
        metadata={"topic": "wifi"},
    ),
    Document(
        page_content="Battery draining fast is caused by background apps, high screen"
        " brightness, and location services running constantly."
        " Lower brightness and close background apps to fix.",
        metadata={"topic": "battery"},
    ),
    Document(
        page_content="Slow computer is caused by too many startup apps, malware, "
        "low RAM, or full hard drive. Clear temp files, uninstall unused apps, "
        "and run disk cleanup.",
        metadata={"topic": "slow computer"},
    ),
    Document(
        page_content="Blue screen of death is caused by driver issues, hardware "
        "failure, or malware. Update all drivers, run Windows memory diagnostic, "
        "and scan for malware.",
        metadata={"topic": "blue screen"},
    ),
    Document(
        page_content="No sound on computer is caused by wrong playback device "
        "selected or outdated audio drivers. Check volume is not muted, "
        "update audio drivers, and set correct default playback device.",
        metadata={"topic": "sound"},
    ),
    Document(
        page_content="Printer not working is usually caused by stuck print "
        "queue or outdated drivers. Clear the print queue, reinstall printer drivers, "
        "and restart the print spooler service.",
        metadata={"topic": "printer"},
    ),
]

# Embeddings
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Vector store
vectorstore = Chroma.from_documents(
    documents=documents, embedding=embeddings, persist_directory="./chroma_db"
)

# retriever = vectorstore.as_retriever(
#     search_type="similarity_score_threshold",
#     search_kwargs={
#         "k": 3,
#         "score_threshold": 0.5  # 0 to 1, higher = more strict
#     }
# )

retriever = vectorstore.as_retriever(search_kwargs={"k": 2})


def retrieve_docs(query: str) -> str:
    docs = retriever.invoke(query)
    if docs:
        return "\n\n".join([doc.page_content for doc in docs])
    return "No relevant documentation found."
