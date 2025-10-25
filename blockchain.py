import streamlit as st
import hashlib
import json
from time import time
from uuid import uuid4

# ------------------------------
# Blockchain Class
# ------------------------------
class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.nodes = set()
        self.create_block(proof=100, previous_hash='1')  # Genesis block

    def create_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.current_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]) if self.chain else '1',
        }
        self.current_transactions = []
        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount):
        self.current_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
        })
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def proof_of_work(self, last_proof):
        proof = 0
        while not self.is_valid_proof(last_proof, proof):
            proof += 1
        return proof

    @staticmethod
    def is_valid_proof(last_proof, proof):
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

    @property
    def last_block(self):
        return self.chain[-1] if self.chain else None


# ------------------------------
# Streamlit UI
# ------------------------------
st.set_page_config(page_title="Blockchain Simulator", page_icon="🪙", layout="wide")

# Initialize blockchain
if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()
    st.session_state.node_identifier = str(uuid4()).replace('-', '')

blockchain = st.session_state.blockchain

# ------------------------------
# Custom UI Styling
# ------------------------------
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: white;
    }
    .stButton>button {
        background-color: #00b4d8;
        color: white;
        border-radius: 10px;
        font-weight: bold;
        padding: 0.6em 1.2em;
    }
    .stTextInput>div>div>input {
        background-color: #1c1f26;
        color: white;
    }
    .stTextArea>div>textarea {
        background-color: #1c1f26;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🪙 Simple Blockchain Simulator")
st.markdown("### A beginner-friendly blockchain visualized using **Streamlit** 🚀")

# ------------------------------
# Sidebar Menu
# ------------------------------
menu = st.sidebar.radio("📋 Select Action", ["View Blockchain", "Add Transaction", "Mine Block"])

# ------------------------------
# View Blockchain
# ------------------------------
if menu == "View Blockchain":
    st.subheader("⛓️ Full Blockchain")
    st.write(f"Total Blocks: {len(blockchain.chain)}")
    for block in blockchain.chain:
        with st.expander(f"Block #{block['index']}"):
            st.json(block)

# ------------------------------
# Add Transaction
# ------------------------------
elif menu == "Add Transaction":
    st.subheader("💸 Create a New Transaction")

    sender = st.text_input("Sender Address")
    recipient = st.text_input("Recipient Address")
    amount = st.number_input("Amount", min_value=0.01, step=0.01)

    if st.button("Add Transaction"):
        if not sender or not recipient or amount <= 0:
            st.error("Please enter valid transaction details.")
        else:
            index = blockchain.new_transaction(sender, recipient, amount)
            st.success(f"✅ Transaction added! It will be included in Block {index}.")

    st.markdown("#### Current Pending Transactions:")
    st.json(blockchain.current_transactions if blockchain.current_transactions else "No pending transactions")

# ------------------------------
# Mine Block
# ------------------------------
elif menu == "Mine Block":
    st.subheader("⛏️ Mine a New Block")

    last_block = blockchain.last_block
    last_proof = last_block['proof'] if last_block else 100

    if st.button("Start Mining"):
        with st.spinner("Mining new block... ⏳"):
            proof = blockchain.proof_of_work(last_proof)
            blockchain.new_transaction(sender="0", recipient=st.session_state.node_identifier, amount=1)
            previous_hash = blockchain.hash(last_block)
            block = blockchain.create_block(proof, previous_hash)
            st.balloons()
            st.success("🎉 New Block Mined Successfully!")
            st.json(block)

    st.markdown("#### Miner Address:")
    st.code(st.session_state.node_identifier)

