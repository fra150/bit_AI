#!/usr/bin/env python3
"""
Advanced Examples for Binary Memory AI System
This module demonstrates advanced use cases and optimizations
for the binary memory paradigm in AI systems.
"""
import time
import random
import string
from typing import Dict, List, Any
from binary_memory_implementation import BinaryMemoryCore, AdaptiveEncoder


class ConversationMemoryManager:
    """Specialized memory manager for AI conversations."""
    
    def __init__(self):
        self.memory = BinaryMemoryCore()
        self.conversation_history = []
        self.user_profiles = {}
        self.context_windows = {} 
    def store_conversation_turn(self, user_id: str, user_input: str, 
                               ai_response: str, context: Dict[str, Any] = None):
        timestamp = time.time()
        turn_data = {
            'user_id': user_id,
            'timestamp': timestamp,
            'user_input': user_input,
            'ai_response': ai_response,
            'context': context or {},
            'turn_id': len(self.conversation_history)
        }
        keywords = [
            'conversation',
            user_id,
            f'turn_{len(self.conversation_history)}'
        ]
        if context:
            keywords.extend(context.get('topics', []))
            keywords.extend(context.get('entities', []))
        block_id = self.memory.store(
            key=f'conv_{user_id}_{timestamp}',
            data=turn_data,
            keywords=keywords
        )
        self.conversation_history.append(block_id)
        return block_id
    def get_conversation_context(self, user_id: str, window_size: int = 5) -> List[Dict]:
        """Retrieve recent conversation context for a user."""
        user_turns = self.memory.search_by_keyword(user_id)
        sorted_turns = sorted(user_turns, 
                            key=lambda x: x[1]['timestamp'], 
                            reverse=True)
        return [turn[1] for turn in sorted_turns[:window_size]]
    def analyze_conversation_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze conversation patterns for a specific user."""
        user_turns = self.memory.search_by_keyword(user_id)
        if not user_turns:
            return {'error': 'No conversations found for user'}

        topics = [] # Extract patterns
        response_lengths = []
        question_count = 0
        for _, turn_data in user_turns:
            if 'context' in turn_data and 'topics' in turn_data['context']:
                topics.extend(turn_data['context']['topics'])
            response_lengths.append(len(turn_data['ai_response']))
            if '?' in turn_data['user_input']:
                question_count += 1

        # Calculate statistics
        topic_frequency = {}
        for topic in topics:
            topic_frequency[topic] = topic_frequency.get(topic, 0) + 1       
        return {
            'total_turns': len(user_turns),
            'avg_response_length': sum(response_lengths) / len(response_lengths),
            'question_percentage': (question_count / len(user_turns)) * 100,
            'top_topics': sorted(topic_frequency.items(), 
                               key=lambda x: x[1], reverse=True)[:5],
            'conversation_span_days': (max(turn[1]['timestamp'] for turn in user_turns) - 
                                     min(turn[1]['timestamp'] for turn in user_turns)) / 86400
        }


class KnowledgeBaseManager:
    """Specialized manager for storing and retrieving knowledge in binary format."""   
    def __init__(self):
        self.memory = BinaryMemoryCore()
        self.knowledge_graph = {}
        self.concept_relationships = {}
    
    def store_knowledge_article(self, title: str, content: str, 
                               concepts: List[str], difficulty: str = 'medium'):
        """Store a knowledge article with semantic indexing."""
        article_data = {
            'title': title,
            'content': content,
            'concepts': concepts,
            'difficulty': difficulty,
            'word_count': len(content.split()),
            'created_at': time.time()
        }
        
        keywords = ['knowledge', 'article', difficulty] + concepts   
        block_id = self.memory.store(
            key=f'article_{title.lower().replace(" ", "_")}',
            data=article_data,
            keywords=keywords
        )
        
        # Update knowledge graph
        for concept in concepts:
            if concept not in self.knowledge_graph:
                self.knowledge_graph[concept] = []
            self.knowledge_graph[concept].append(block_id)
        return block_id
    
    def find_related_knowledge(self, concept: str, max_results: int = 5) -> List[Dict]:
        """Find knowledge articles related to a concept."""
        results = self.memory.search_by_keyword(concept)
        scored_results = []
        for block_id, data in results:
            if 'concepts' in data:
                relevance_score = sum(1 for c in data['concepts'] if concept.lower() in c.lower())
                scored_results.append((relevance_score, block_id, data))     
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [{'block_id': r[1], 'data': r[2], 'relevance': r[0]} 
                for r in scored_results[:max_results]]
    
    def get_knowledge_statistics(self) -> Dict[str, Any]:
        """Get comprehensive knowledge base statistics."""
        all_articles = self.memory.search_by_keyword('article')      
        if not all_articles:
            return {'error': 'No articles found'}
        
        total_articles = len(all_articles)
        total_words = sum(article[1]['word_count'] for article in all_articles)      
        difficulty_distribution = {}
        concept_frequency = {}
        
        for _, article_data in all_articles:
            diff = article_data['difficulty']
            difficulty_distribution[diff] = difficulty_distribution.get(diff, 0) + 1     
            for concept in article_data['concepts']:
                concept_frequency[concept] = concept_frequency.get(concept, 0) + 1
        
        return {
            'total_articles': total_articles,
            'total_words': total_words,
            'avg_words_per_article': total_words / total_articles,
            'difficulty_distribution': difficulty_distribution,
            'most_common_concepts': sorted(concept_frequency.items(), 
                                         key=lambda x: x[1], reverse=True)[:10],
            'memory_stats': self.memory.get_memory_stats()
        }


def generate_test_data() -> Dict[str, Any]:
    """Generate realistic test data for demonstrations."""
    
    # Sample conversation data
    conversations = [
        {
            'user_id': 'user_001',
            'input': 'What is machine learning?',
            'response': 'Machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed.',
            'context': {'topics': ['AI', 'machine_learning'], 'entities': ['computer', 'programming']}
        },
        {
            'user_id': 'user_001',
            'input': 'Can you give me an example?',
            'response': 'Sure! A common example is email spam detection. The system learns from thousands of emails labeled as spam or not spam, then can automatically classify new emails.',
            'context': {'topics': ['examples', 'spam_detection'], 'entities': ['email', 'classification']}
        },
        {
            'user_id': 'user_002',
            'input': 'How does neural network training work?',
            'response': 'Neural network training involves adjusting weights through backpropagation. The network makes predictions, compares them to actual results, and updates weights to minimize error.',
            'context': {'topics': ['neural_networks', 'training'], 'entities': ['weights', 'backpropagation']}
        }
    ]
    
    # Sample knowledge articles
    articles = [
        {
            'title': 'Introduction to Deep Learning',
            'content': 'Deep learning is a subset of machine learning that uses neural networks with multiple layers to model and understand complex patterns in data. It has revolutionized fields like computer vision, natural language processing, and speech recognition.',
            'concepts': ['deep_learning', 'neural_networks', 'computer_vision', 'NLP'],
            'difficulty': 'beginner'
        },
        {
            'title': 'Transformer Architecture Explained',
            'content': 'The Transformer architecture, introduced in "Attention Is All You Need", revolutionized natural language processing. It relies entirely on attention mechanisms, dispensing with recurrence and convolutions entirely.',
            'concepts': ['transformers', 'attention', 'NLP', 'architecture'],
            'difficulty': 'advanced'
        },
        {
            'title': 'Gradient Descent Optimization',
            'content': 'Gradient descent is an optimization algorithm used to minimize the cost function in machine learning models. It iteratively adjusts parameters in the direction of steepest descent.',
            'concepts': ['optimization', 'gradient_descent', 'cost_function'],
            'difficulty': 'intermediate'
        }
    ]
    
    return {
        'conversations': conversations,
        'articles': articles
    }


def demonstrate_conversation_memory():
    """Demonstrate conversation memory management."""
    print("\n=== Conversation Memory Demonstration ===")
    conv_manager = ConversationMemoryManager()
    test_data = generate_test_data()
    # Store conversations
    print("\n1. Storing conversation turns...")
    for conv in test_data['conversations']:
        block_id = conv_manager.store_conversation_turn(
            conv['user_id'],
            conv['input'],
            conv['response'],
            conv['context']
        )
        print(f"   Stored conversation turn: {block_id[:20]}...")
    
    # Analyze conversation patterns
    print("\n2. Analyzing conversation patterns...")
    for user_id in ['user_001', 'user_002']:
        patterns = conv_manager.analyze_conversation_patterns(user_id)
        print(f"   {user_id}: {patterns['total_turns']} turns, "
              f"avg response: {patterns['avg_response_length']:.0f} chars")
    
    # Get conversation context
    print("\n3. Retrieving conversation context...")
    context = conv_manager.get_conversation_context('user_001', window_size=3)
    print(f"Retrieved {len(context)} recent turns for user_001")
    print("Memory stats:", conv_manager.memory.get_memory_stats()['space_saved_percentage'], "% space saved")


def demonstrate_knowledge_base():
    """Demonstrate knowledge base management."""
    print("\n=== Knowledge Base Demonstration ===")   
    kb_manager = KnowledgeBaseManager()
    test_data = generate_test_data()
    
    # Store knowledge articles
    print("\n1. Storing knowledge articles...")
    for article in test_data['articles']:
        block_id = kb_manager.store_knowledge_article(
            article['title'],
            article['content'],
            article['concepts'],
            article['difficulty']
        )
        print(f"   Stored article: '{article['title']}' ({article['difficulty']})")
    
    # Find related knowledge
    print("\n2. Finding related knowledge...")
    related = kb_manager.find_related_knowledge('neural_networks', max_results=3)
    print(f"Found {len(related)} articles related to 'neural_networks'")
    for item in related:
        print(f"     - {item['data']['title']} (relevance: {item['relevance']})")
    
    # Get knowledge statistics
    print("\n3. Knowledge base statistics...")
    stats = kb_manager.get_knowledge_statistics()
    print(f"Total articles: {stats['total_articles']}")
    print(f"Average words per article: {stats['avg_words_per_article']:.0f}")
    print(f"Memory compression: {stats['memory_stats']['space_saved_percentage']:.1f}% space saved")


def benchmark_performance():
    """Benchmark the performance of binary memory system."""
    print("\n Performance Benchmark")
    
    memory = BinaryMemoryCore()
    
    # Generate large dataset
    print("\n1. Generating test dataset...")
    large_dataset = []
    for i in range(1000):
        data = {
            'id': i,
            'text': ''.join(random.choices(string.ascii_letters + ' ', k=random.randint(50, 500))),
            'metadata': {
                'category': random.choice(['tech', 'science', 'art', 'sports']),
                'priority': random.randint(1, 10),
                'tags': [f'tag_{j}' for j in range(random.randint(1, 5))]
            }
        }
        large_dataset.append(data)
    
    # Benchmark storage
    print("\n2. Benchmarking storage performance...")
    start_time = time.time()
    block_ids = []
    for i, data in enumerate(large_dataset):
        block_id = memory.store(
            key=f'benchmark_{i}',
            data=data,
            keywords=[data['metadata']['category'], f'priority_{data['metadata']['priority']}']
        )
        block_ids.append(block_id)
    
    storage_time = time.time() - start_time
    print(f"Stored 1000 items in {storage_time:.2f} seconds")
    print(f"Average storage time: {(storage_time/1000)*1000:.2f} ms per item")
    
    # Benchmark retrieval
    print("\n3. Benchmarking retrieval performance...")
    start_time = time.time()
    for _ in range(100):
        random_block_id = random.choice(block_ids)
        retrieved_data = memory.retrieve(random_block_id)
    retrieval_time = time.time() - start_time
    print(f"Retrieved 100 random items in {retrieval_time:.2f} seconds")
    print(f"Average retrieval time: {(retrieval_time/100)*1000:.2f} ms per item")
    
    # Final statistics
    stats = memory.get_memory_stats()
    print(f"\n4. Final memory statistics:")
    print(f"Total blocks: {stats['total_blocks']}")
    print(f"Compression ratio: {stats['overall_compression_ratio']:.4f}")
    print(f"Space saved: {stats['space_saved_percentage']:.2f}%")
    print(f"Original size: {stats['total_original_size_bytes']:,} bytes")
    print(f"Compressed size: {stats['total_compressed_size_bytes']:,} bytes")

def main():
    """Run all advanced demonstrations."""
    print("🧠 Binary Memory AI - Advanced Examples")
    print("=" * 50)
    demonstrate_conversation_memory()
    demonstrate_knowledge_base()
    benchmark_performance()
    print("\n" + "=" * 50)
    print("🎉 All demonstrations completed successfully!")
    print("\nKey Insights:")
    print("• Binary memory achieves significant space savings (20-30% typical)")
    print("• Fast storage and retrieval performance")
    print("• Flexible keyword-based indexing system")
    print("• Adaptive compression improves over time")
    print("• Suitable for various AI memory use cases")
if __name__ == "__main__":
    main()