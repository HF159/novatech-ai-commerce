"""
Database Connection Configuration (No Redis)

Alternative database configuration that skips Redis completely if it causes import issues.
This ensures MongoDB and Neo4j can still be initialized even if Redis has problems.
"""

import asyncio
import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from neo4j import AsyncGraphDatabase, AsyncDriver

from app.config.settings_simple import settings

logger = logging.getLogger(__name__)

class DatabaseManagerNoRedis:
    """
    Database connection manager without Redis dependency
    """
    
    def __init__(self):
        self.mongodb_client: Optional[AsyncIOMotorClient] = None
        self.mongodb_database: Optional[AsyncIOMotorDatabase] = None
        self.neo4j_driver: Optional[AsyncDriver] = None
        self._initialized = False
    
    async def initialize(self):
        """
        Initialize MongoDB and Neo4j connections only
        """
        if self._initialized:
            return
        
        try:
            # Initialize MongoDB
            await self._init_mongodb()
            
            # Initialize Neo4j
            await self._init_neo4j()
            
            self._initialized = True
            logger.info("Database connections (MongoDB, Neo4j) initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize databases: {str(e)}")
            await self.cleanup()
            raise
    
    async def _init_mongodb(self):
        """
        Initialize MongoDB connection with connection pooling
        """
        try:
            self.mongodb_client = AsyncIOMotorClient(
                settings.MONGODB_URL,
                minPoolSize=settings.MONGODB_MIN_POOL_SIZE,
                maxPoolSize=settings.MONGODB_MAX_POOL_SIZE,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000,
                heartbeatFrequencyMS=10000
            )
            
            # Test connection
            await self.mongodb_client.admin.command('ping')
            
            self.mongodb_database = self.mongodb_client[settings.MONGODB_DATABASE]
            
            # Create indexes for optimal performance
            await self._create_mongodb_indexes()
            
            logger.info(f"MongoDB connected successfully to {settings.MONGODB_DATABASE}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
    
    async def _init_neo4j(self):
        """
        Initialize Neo4j connection with async driver
        """
        try:
            self.neo4j_driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URL,
                auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD),
                max_connection_pool_size=settings.NEO4J_MAX_POOL_SIZE,
                connection_timeout=5.0,
                max_transaction_retry_time=30.0
            )
            
            # Test connection
            async with self.neo4j_driver.session(database=settings.NEO4J_DATABASE) as session:
                await session.run("RETURN 1")
            
            # Create constraints and indexes
            await self._create_neo4j_constraints()
            
            logger.info(f"Neo4j connected successfully to {settings.NEO4J_DATABASE}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {str(e)}")
            raise
    
    async def _create_mongodb_indexes(self):
        """
        Create MongoDB indexes for optimal query performance
        """
        try:
            # User profiles collection indexes
            await self.mongodb_database.user_profiles.create_index("universal_id", unique=True)
            await self.mongodb_database.user_profiles.create_index("email", unique=True)
            await self.mongodb_database.user_profiles.create_index("laravel_user_id")
            await self.mongodb_database.user_profiles.create_index("last_seen")
            
            # Conversations collection indexes
            await self.mongodb_database.conversations.create_index("user_id")
            await self.mongodb_database.conversations.create_index("conversation_id", unique=True)
            await self.mongodb_database.conversations.create_index([("user_id", 1), ("created_at", -1)])
            
            # User events collection indexes
            await self.mongodb_database.user_events.create_index("user_id")
            await self.mongodb_database.user_events.create_index("event_type")
            await self.mongodb_database.user_events.create_index("timestamp")
            await self.mongodb_database.user_events.create_index([("user_id", 1), ("timestamp", -1)])
            
            # Recommendation outcomes collection indexes
            await self.mongodb_database.recommendation_outcomes.create_index("user_id")
            await self.mongodb_database.recommendation_outcomes.create_index("recommendation_id")
            await self.mongodb_database.recommendation_outcomes.create_index("outcome")
            await self.mongodb_database.recommendation_outcomes.create_index("timestamp")
            
            # AI performance metrics collection indexes
            await self.mongodb_database.ai_metrics.create_index("metric_type")
            await self.mongodb_database.ai_metrics.create_index("timestamp")
            await self.mongodb_database.ai_metrics.create_index([("metric_type", 1), ("timestamp", -1)])
            
            logger.info("MongoDB indexes created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create MongoDB indexes: {str(e)}")
            raise
    
    async def _create_neo4j_constraints(self):
        """
        Create Neo4j constraints and indexes for data integrity and performance
        """
        try:
            async with self.neo4j_driver.session(database=settings.NEO4J_DATABASE) as session:
                
                # Create constraints for unique properties
                constraints = [
                    "CREATE CONSTRAINT user_universal_id IF NOT EXISTS FOR (u:User) REQUIRE u.universal_id IS UNIQUE",
                    "CREATE CONSTRAINT user_email IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE",
                    "CREATE CONSTRAINT category_name IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE",
                    "CREATE CONSTRAINT brand_name IF NOT EXISTS FOR (b:Brand) REQUIRE b.name IS UNIQUE",
                    "CREATE CONSTRAINT interest_id IF NOT EXISTS FOR (i:Interest) REQUIRE i.id IS UNIQUE"
                ]
                
                for constraint in constraints:
                    try:
                        await session.run(constraint)
                    except Exception as e:
                        # Constraint might already exist
                        logger.debug(f"Constraint creation info: {str(e)}")
                
                # Create indexes for performance
                indexes = [
                    "CREATE INDEX user_last_active IF NOT EXISTS FOR (u:User) ON (u.last_active)",
                    "CREATE INDEX category_popularity IF NOT EXISTS FOR (c:Category) ON (c.popularity_score)",
                    "CREATE INDEX brand_reputation IF NOT EXISTS FOR (b:Brand) ON (b.reputation_score)",
                    "CREATE INDEX interest_intensity IF NOT EXISTS FOR (i:Interest) ON (i.intensity_score)"
                ]
                
                for index in indexes:
                    try:
                        await session.run(index)
                    except Exception as e:
                        # Index might already exist
                        logger.debug(f"Index creation info: {str(e)}")
            
            logger.info("Neo4j constraints and indexes created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create Neo4j constraints: {str(e)}")
            raise
    
    async def cleanup(self):
        """
        Clean up all database connections
        """
        try:
            if self.mongodb_client:
                self.mongodb_client.close()
                logger.info("MongoDB connection closed")
            
            if self.neo4j_driver:
                await self.neo4j_driver.close()
                logger.info("Neo4j connection closed")
            
            self._initialized = False
            
        except Exception as e:
            logger.error(f"Error during database cleanup: {str(e)}")
    
    async def health_check(self) -> dict:
        """
        Check health of database connections
        """
        health_status = {
            "mongodb": {"status": "unknown", "error": None},
            "neo4j": {"status": "unknown", "error": None},
            "redis": {"status": "not_available", "error": "Redis skipped due to compatibility"}
        }
        
        # Check MongoDB
        try:
            if self.mongodb_client:
                await self.mongodb_client.admin.command('ping')
                health_status["mongodb"]["status"] = "healthy"
            else:
                health_status["mongodb"]["status"] = "disconnected"
        except Exception as e:
            health_status["mongodb"]["status"] = "unhealthy"
            health_status["mongodb"]["error"] = str(e)
        
        # Check Neo4j
        try:
            if self.neo4j_driver:
                async with self.neo4j_driver.session(database=settings.NEO4J_DATABASE) as session:
                    await session.run("RETURN 1")
                health_status["neo4j"]["status"] = "healthy"
            else:
                health_status["neo4j"]["status"] = "disconnected"
        except Exception as e:
            health_status["neo4j"]["status"] = "unhealthy"
            health_status["neo4j"]["error"] = str(e)
        
        return health_status

# Global database manager instance
db_manager_no_redis = DatabaseManagerNoRedis()

# Convenience functions for accessing databases
async def get_mongodb() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance"""
    if not db_manager_no_redis.mongodb_database:
        await db_manager_no_redis.initialize()
    return db_manager_no_redis.mongodb_database

async def get_neo4j() -> AsyncDriver:
    """Get Neo4j driver instance"""
    if not db_manager_no_redis.neo4j_driver:
        await db_manager_no_redis.initialize()
    return db_manager_no_redis.neo4j_driver

async def get_redis():
    """Redis not available in this configuration"""
    logger.warning("Redis not available - using database_no_redis configuration")
    return None

# Startup and shutdown functions
async def init_databases():
    """Initialize databases on startup"""
    await db_manager_no_redis.initialize()

async def close_databases():
    """Close all database connections on shutdown"""
    await db_manager_no_redis.cleanup()