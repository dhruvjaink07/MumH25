"""
Base agent class defining the interface for all agents in the system.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncio
import logging
from pydantic import BaseModel


class AgentConfig(BaseModel):
    """Configuration for an agent."""
    name: str
    enabled: bool = True
    retry_attempts: int = 3
    timeout_seconds: int = 30
    log_level: str = "INFO"


class AgentMessage(BaseModel):
    """Message passed between agents."""
    sender: str
    recipient: str
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    correlation_id: Optional[str] = None


class AgentResponse(BaseModel):
    """Response from an agent."""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseAgent(ABC):
    """Base class for all agents in the system."""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.name = config.name
        self.logger = logging.getLogger(f"agent.{self.name}")
        self.logger.setLevel(getattr(logging, config.log_level))
        self._running = False
        self._message_queue = asyncio.Queue()
        
    async def start(self) -> None:
        """Start the agent."""
        self.logger.info(f"Starting agent: {self.name}")
        self._running = True
        await self.initialize()
        
    async def stop(self) -> None:
        """Stop the agent."""
        self.logger.info(f"Stopping agent: {self.name}")
        self._running = False
        await self.cleanup()
        
    async def initialize(self) -> None:
        """Initialize agent-specific resources."""
        pass
        
    async def cleanup(self) -> None:
        """Clean up agent-specific resources."""
        pass
        
    @abstractmethod
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process a message and return a response."""
        pass
        
    async def send_message(self, message: AgentMessage) -> None:
        """Send a message to this agent's queue."""
        await self._message_queue.put(message)
        
    async def process_messages(self) -> None:
        """Process messages from the queue."""
        while self._running:
            try:
                message = await asyncio.wait_for(
                    self._message_queue.get(), 
                    timeout=1.0
                )
                
                start_time = asyncio.get_event_loop().time()
                response = await self.process(message)
                end_time = asyncio.get_event_loop().time()
                
                response.execution_time_ms = (end_time - start_time) * 1000
                
                self.logger.debug(
                    f"Processed message {message.message_type} in "
                    f"{response.execution_time_ms:.2f}ms"
                )
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"Error processing message: {str(e)}")
                
    def is_running(self) -> bool:
        """Check if the agent is running."""
        return self._running
        
    def get_status(self) -> Dict[str, Any]:
        """Get agent status information."""
        return {
            "name": self.name,
            "running": self._running,
            "queue_size": self._message_queue.qsize(),
            "config": self.config.dict()
        }
