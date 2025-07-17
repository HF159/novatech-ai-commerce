"""
Background Task Scheduler

Handles periodic tasks for the Neo4j Interest Graph system including:
- Calculating frequently-bought-together relationships
- Applying interest decay
- Updating product analytics
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional

from app.database.neo4j_db import (
    calculate_frequently_bought_together_relationships,
    apply_interest_decay
)
from app.services.memory_service import memory_service

logger = logging.getLogger(__name__)

class TaskScheduler:
    """
    Simple task scheduler for background operations
    """
    
    def __init__(self):
        self.running = False
        self.tasks = {}
        
    async def start(self):
        """Start the task scheduler"""
        if self.running:
            return
            
        self.running = True
        logger.info("Starting task scheduler...")
        
        # Schedule tasks
        self.tasks["frequently_bought_together"] = asyncio.create_task(
            self._schedule_frequently_bought_together()
        )
        
        self.tasks["interest_decay"] = asyncio.create_task(
            self._schedule_interest_decay()
        )
        
        self.tasks["memory_cleanup"] = asyncio.create_task(
            self._schedule_memory_cleanup()
        )
        
        logger.info("Task scheduler started")
    
    async def stop(self):
        """Stop the task scheduler"""
        if not self.running:
            return
            
        self.running = False
        logger.info("Stopping task scheduler...")
        
        # Cancel all tasks
        for task_name, task in self.tasks.items():
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    logger.info(f"Cancelled task: {task_name}")
        
        self.tasks.clear()
        logger.info("Task scheduler stopped")
    
    async def _schedule_frequently_bought_together(self):
        """
        Schedule frequently-bought-together relationship calculations
        Runs every 6 hours
        """
        while self.running:
            try:
                logger.info("Starting frequently-bought-together calculation...")
                success = await calculate_frequently_bought_together_relationships()
                
                if success:
                    logger.info("Frequently-bought-together calculation completed successfully")
                else:
                    logger.warning("Frequently-bought-together calculation failed")
                
                # Wait 6 hours before next run
                await asyncio.sleep(6 * 60 * 60)  # 6 hours
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in frequently-bought-together calculation: {str(e)}")
                # Wait 1 hour before retry on error
                await asyncio.sleep(60 * 60)
    
    async def _schedule_interest_decay(self):
        """
        Schedule interest decay application
        Runs every 24 hours
        """
        while self.running:
            try:
                logger.info("Starting interest decay application...")
                success = await apply_interest_decay(decay_factor=0.95)  # 5% decay
                
                if success:
                    logger.info("Interest decay applied successfully")
                else:
                    logger.warning("Interest decay application failed")
                
                # Wait 24 hours before next run
                await asyncio.sleep(24 * 60 * 60)  # 24 hours
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in interest decay application: {str(e)}")
                # Wait 4 hours before retry on error
                await asyncio.sleep(4 * 60 * 60)
    
    async def _schedule_memory_cleanup(self):
        """
        Schedule memory cleanup task
        Runs every 1 hour to clean up expired sessions and optimize memory
        """
        while self.running:
            try:
                logger.info("Starting memory cleanup...")
                await memory_service.cleanup_expired_sessions()
                logger.info("Memory cleanup completed successfully")
                
                # Wait 1 hour before next run
                await asyncio.sleep(60 * 60)  # 1 hour
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in memory cleanup: {str(e)}")
                # Wait 30 minutes before retry on error
                await asyncio.sleep(30 * 60)
    
    async def run_task_now(self, task_name: str) -> bool:
        """
        Manually trigger a task to run immediately
        
        Args:
            task_name: Name of the task to run ("frequently_bought_together" or "interest_decay")
            
        Returns:
            bool: True if task completed successfully
        """
        try:
            if task_name == "frequently_bought_together":
                logger.info("Manually triggering frequently-bought-together calculation...")
                return await calculate_frequently_bought_together_relationships()
                
            elif task_name == "interest_decay":
                logger.info("Manually triggering interest decay...")
                return await apply_interest_decay(decay_factor=0.95)
                
            else:
                logger.error(f"Unknown task name: {task_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error running task {task_name}: {str(e)}")
            return False
    
    def get_task_status(self) -> dict:
        """Get status of all scheduled tasks"""
        status = {
            "scheduler_running": self.running,
            "tasks": {}
        }
        
        for task_name, task in self.tasks.items():
            status["tasks"][task_name] = {
                "running": not task.done(),
                "cancelled": task.cancelled(),
                "exception": str(task.exception()) if task.done() and task.exception() else None
            }
        
        return status

# Global task scheduler instance
task_scheduler = TaskScheduler()