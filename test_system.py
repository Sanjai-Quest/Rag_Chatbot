"""Test script to verify the chatbot system is working correctly."""
import asyncio
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings as ChromaSettings

print("=" * 60)
print("CHATBOT SYSTEM TEST REPORT")
print("=" * 60)

# Test 1: Vector Database
print("\n1. VECTOR DATABASE TEST")
print("-" * 40)
try:
    client = chromadb.PersistentClient(
        path='./chroma_db',
        settings=ChromaSettings(anonymized_telemetry=False)
    )
    
    hr_coll = client.get_collection('hr_policies')
    it_coll = client.get_collection('it_support')
    
    hr_count = hr_coll.count()
    it_count = it_coll.count()
    
    print(f"✅ HR Policies Collection: {hr_count} documents")
    print(f"✅ IT Support Collection: {it_count} documents")
    
    if hr_count > 0 and it_count > 0:
        print("✅ Vector database is populated")
    else:
        print("❌ Vector database is empty!")
except Exception as e:
    print(f"❌ Error accessing vector database: {e}")

# Test 2: Embedding Model
print("\n2. EMBEDDING MODEL TEST")
print("-" * 40)
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
    test_query = "What is the leave policy?"
    embedding = model.encode(test_query)
    print(f"✅ Embedding model loaded")
    print(f"✅ Generated embedding of size: {len(embedding)}")
except Exception as e:
    print(f"❌ Error loading embedding model: {e}")

# Test 3: Document Retrieval
print("\n3. DOCUMENT RETRIEVAL TEST")
print("-" * 40)
try:
    query = "What is the leave policy?"
    query_emb = model.encode(query).tolist()
    
    hr_results = hr_coll.query(
        query_embeddings=[query_emb],
        n_results=3
    )
    
    print(f"Query: '{query}'")
    print(f"Found {len(hr_results['ids'][0])} documents")
    
    if len(hr_results['ids'][0]) > 0:
        print("\nTop results:")
        for i, (doc_id, distance, metadata) in enumerate(zip(
            hr_results['ids'][0],
            hr_results['distances'][0],
            hr_results['metadatas'][0]
        ), 1):
            similarity = 1 - distance
            print(f"  {i}. Similarity: {similarity:.3f} | Source: {metadata.get('source', 'N/A')} | Page: {metadata.get('page', 'N/A')}")
            if similarity >= 0.7:
                print(f"     ✅ Above threshold (0.7)")
            else:
                print(f"     ❌ Below threshold (0.7)")
    else:
        print("❌ No documents found!")
        
except Exception as e:
    print(f"❌ Error during retrieval: {e}")

# Test 4: RAG Engine
print("\n4. RAG ENGINE TEST")
print("-" * 40)
try:
    from rag_engine import get_rag_engine
    rag = get_rag_engine()
    print("✅ RAG Engine initialized")
    
    # Test document retrieval
    docs = rag.retrieve_relevant_documents(query, "hr")
    print(f"✅ Retrieved {len(docs)} documents via RAG")
    
    if len(docs) > 0:
        print("\nDocument details:")
        for i, doc in enumerate(docs, 1):
            print(f"  {i}. {doc['source']} - Page {doc['page']} (Score: {doc['similarity_score']:.3f})")
    else:
        print("⚠️  No documents retrieved (may need to adjust similarity threshold)")
        
except Exception as e:
    print(f"❌ Error initializing RAG: {e}")

# Test 5: Gemini API Status
print("\n5. GEMINI API TEST")
print("-" * 40)
try:
    from config import settings
    import google.generativeai as genai
    
    if settings.gemini_api_key and settings.gemini_api_key not in ["your-gemini-api-key-here", "demo-key"]:
        print(f"✅ Gemini API key configured")
        try:
            genai.configure(api_key=settings.gemini_api_key)
            model = genai.GenerativeModel('gemini-pro')
            # Try a simple test
            response = model.generate_content("Say hello")
            print(f"✅ Gemini API is working")
            print(f"   Response: {response.text[:50]}...")
        except Exception as e:
            print(f"⚠️  Gemini API configured but not responding: {e}")
            print(f"   ℹ️  Fallback mode will be used")
    else:
        print("⚠️  Gemini API key not configured")
        print("   ℹ️  System will use fallback mode (direct document responses)")
except Exception as e:
    print(f"⚠️  Could not test Gemini API: {e}")

# Test 6: Full Query Test
print("\n6. FULL QUERY TEST")
print("-" * 40)
try:
    async def test_query():
        from rag_engine import get_rag_engine
        rag = get_rag_engine()
        
        result = await rag.process_query(
            query="What is the leave policy?",
            category="hr"
        )
        
        print(f"Query: {result['query']}")
        print(f"Answer: {result['answer'][:200]}...")
        print(f"Sources: {len(result['sources'])} documents")
        print(f"Category: {result['category']}")
        print(f"Processing time: {result['processing_time']:.2f}s")
        
        if len(result['sources']) > 0:
            print("\n✅ SYSTEM IS WORKING! Documents retrieved and answer generated.")
        else:
            print("\n⚠️  No sources found - check similarity threshold")
        
        return result
    
    result = asyncio.run(test_query())
    
except Exception as e:
    print(f"❌ Error during full query test: {e}")
    import traceback
    traceback.print_exc()

# Summary
print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print("\n✅ = Working | ⚠️ = Warning | ❌ = Error")
print("\nIf you see '⚠️ Gemini API' but other tests pass,")
print("the system will work in fallback mode (uses document content directly)")
print("\nTo enable Gemini:")
print("1. Get API key from: https://makersuite.google.com/app/apikey")
print("2. Add to .env file: GEMINI_API_KEY=your-key-here")
print("3. Restart server: python main.py")
print("\n" + "=" * 60)
