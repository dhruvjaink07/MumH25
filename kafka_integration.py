"""
Kafka integration for production-grade message passing.
This would replace the simple asyncio.Queue approach with Apache Kafka.
"""
import asyncio
import json
from typing import Dict, Any, List, Optional
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
import logging
from datetime import datetime

from agents.base import AgentMessage, AgentResponse


class KafkaMessageBroker:
    """
    Production Kafka message broker for agent communication.
    This would replace the direct method calls with asynchronous message queues.
    """
    
    def __init__(self, bootstrap_servers: List[str] = None):
        self.bootstrap_servers = bootstrap_servers or ['localhost:9092']
        self.producer = None
        self.consumers = {}
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize Kafka producer and consumers."""
        try:
            # Initialize producer
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda x: json.dumps(x).encode('utf-8'),
                key_serializer=lambda x: x.encode('utf-8') if x else None,
                acks='all',  # Wait for all replicas
                retries=3,
                batch_size=16384,
                linger_ms=10,
                buffer_memory=33554432
            )
            
            self.logger.info("Kafka producer initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Kafka: {e}")
            raise
    
    async def send_message(self, topic: str, message: AgentMessage) -> bool:
        """Send message to Kafka topic."""
        try:
            # Serialize message
            message_data = {
                'sender': message.sender,
                'recipient': message.recipient,
                'message_type': message.message_type,
                'payload': message.payload,
                'timestamp': message.timestamp.isoformat(),
                'correlation_id': message.correlation_id
            }
            
            # Send to Kafka
            future = self.producer.send(
                topic=topic,
                key=message.recipient,  # Partition by recipient
                value=message_data
            )
            
            # Wait for send confirmation
            result = future.get(timeout=10)
            self.logger.debug(f"Message sent to {topic}: {result}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send message to {topic}: {e}")
            return False
    
    async def create_consumer(self, agent_name: str, topics: List[str]) -> KafkaConsumer:
        """Create Kafka consumer for an agent."""
        try:
            consumer = KafkaConsumer(
                *topics,
                bootstrap_servers=self.bootstrap_servers,
                group_id=f"agent_{agent_name}",
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                key_deserializer=lambda x: x.decode('utf-8') if x else None,
                auto_offset_reset='latest',
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                session_timeout_ms=30000,
                max_poll_records=100
            )
            
            self.consumers[agent_name] = consumer
            self.logger.info(f"Created Kafka consumer for {agent_name}")
            return consumer
            
        except Exception as e:
            self.logger.error(f"Failed to create consumer for {agent_name}: {e}")
            raise
    
    async def listen_for_messages(self, agent_name: str, message_handler):
        """Listen for messages from Kafka and process them."""
        consumer = self.consumers.get(agent_name)
        if not consumer:
            raise ValueError(f"No consumer found for agent {agent_name}")
        
        try:
            while True:
                # Poll for messages
                message_batch = consumer.poll(timeout_ms=1000)
                
                for topic_partition, messages in message_batch.items():
                    for message in messages:
                        try:
                            # Deserialize message
                            msg_data = message.value
                            agent_message = AgentMessage(
                                sender=msg_data['sender'],
                                recipient=msg_data['recipient'],
                                message_type=msg_data['message_type'],
                                payload=msg_data['payload'],
                                timestamp=datetime.fromisoformat(msg_data['timestamp']),
                                correlation_id=msg_data.get('correlation_id')
                            )
                            
                            # Process message
                            await message_handler(agent_message)
                            
                        except Exception as e:
                            self.logger.error(f"Error processing message: {e}")
                
                await asyncio.sleep(0.1)  # Prevent busy waiting
                
        except Exception as e:
            self.logger.error(f"Error in message listener for {agent_name}: {e}")
    
    def close(self):
        """Close Kafka connections."""
        if self.producer:
            self.producer.close()
        
        for consumer in self.consumers.values():
            consumer.close()


class KafkaTopicManager:
    """Manages Kafka topics for the patient surge system."""
    
    # Topic definitions for the system
    TOPICS = {
        'data_ingestion': 'surge_system.data.raw',
        'signal_fusion': 'surge_system.data.processed', 
        'demand_forecast': 'surge_system.forecasts',
        'surge_classifier': 'surge_system.classifications',
        'resource_optimizer': 'surge_system.resources',
        'supply_chain': 'surge_system.supplies',
        'advisory': 'surge_system.advisories',
        'evaluation': 'surge_system.evaluation',
        'governance': 'surge_system.governance',
        'orchestrator': 'surge_system.orchestration'
    }
    
    @staticmethod
    def get_topic_for_agent(agent_name: str) -> str:
        """Get Kafka topic name for an agent."""
        return KafkaTopicManager.TOPICS.get(agent_name, f'surge_system.{agent_name}')


# Example of how the orchestrator would work with Kafka
class KafkaOrchestratorAgent:
    """
    Example of how the orchestrator would be modified to use Kafka.
    This shows the production-grade message passing approach.
    """
    
    def __init__(self, kafka_broker: KafkaMessageBroker):
        self.kafka = kafka_broker
        self.logger = logging.getLogger(__name__)
    
    async def send_to_agent_via_kafka(self, agent_name: str, message: AgentMessage) -> bool:
        """Send message to agent via Kafka."""
        topic = KafkaTopicManager.get_topic_for_agent(agent_name)
        return await self.kafka.send_message(topic, message)
    
    async def execute_data_ingestion_with_kafka(self) -> Dict:
        """Execute data ingestion using Kafka messaging."""
        message = AgentMessage(
            sender="orchestrator",
            recipient="data_ingestion",
            message_type="collect_data",
            payload={},
            timestamp=datetime.now()
        )
        
        # Send via Kafka
        success = await self.send_to_agent_via_kafka("data_ingestion", message)
        
        if success:
            # In production, you'd listen for response on a response topic
            # For now, simulate waiting for response
            await asyncio.sleep(1)  # Wait for processing
            return {"status": "data_collected", "timestamp": datetime.now().isoformat()}
        else:
            return {"error": "Failed to send message via Kafka"}


# Configuration for Kafka deployment
KAFKA_CONFIG = {
    "bootstrap_servers": ["kafka-1:9092", "kafka-2:9092", "kafka-3:9092"],
    "replication_factor": 3,
    "partitions": 6,
    "retention_ms": 7 * 24 * 60 * 60 * 1000,  # 7 days
    "cleanup_policy": "delete",
    "compression_type": "snappy"
}

# Topic configurations
TOPIC_CONFIGS = {
    topic: {
        "partitions": 6,
        "replication_factor": 3,
        "retention_ms": 24 * 60 * 60 * 1000,  # 24 hours for most topics
        "cleanup_policy": "delete"
    }
    for topic in KafkaTopicManager.TOPICS.values()
}

# Special configs for high-volume topics
TOPIC_CONFIGS["surge_system.data.raw"].update({
    "partitions": 12,  # More partitions for high throughput
    "retention_ms": 7 * 24 * 60 * 60 * 1000  # Keep raw data longer
})
