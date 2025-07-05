import { useState, useEffect, useCallback, useMemo } from 'react';

interface StockUpdate {
  productId: string;
  stock: number;
  lastUpdated: string;
  lowStockThreshold?: number;
}

interface StockNotification {
  id: string;
  productId: string;
  productName: string;
  type: 'low_stock' | 'out_of_stock' | 'restocked';
  message: string;
  timestamp: string;
}

/**
 * Custom hook for real-time stock tracking
 * Simulates WebSocket connection for live stock updates
 */
export const useRealTimeStock = (productIds: string[] = []) => {
  const [stockData, setStockData] = useState<Record<string, StockUpdate>>({});
  const [notifications, setNotifications] = useState<StockNotification[]>([]);
  const [isConnected, setIsConnected] = useState(false);

  // Simulate stock updates
  const generateStockUpdate = useCallback((productId: string): StockUpdate => {
    const currentStock = stockData[productId]?.stock ?? Math.floor(Math.random() * 100) + 1;
    
    // Simulate realistic stock changes
    const change = Math.floor(Math.random() * 11) - 5; // -5 to +5
    const newStock = Math.max(0, currentStock + change);
    
    return {
      productId,
      stock: newStock,
      lastUpdated: new Date().toISOString(),
      lowStockThreshold: 10
    };
  }, [stockData]);

  // Generate notification based on stock update
  const generateNotification = useCallback((update: StockUpdate, productName: string): StockNotification | null => {
    const { productId, stock, lowStockThreshold = 10 } = update;
    const previousStock = stockData[productId]?.stock;
    
    if (previousStock === undefined) return null;

    let notification: StockNotification | null = null;

    // Out of stock
    if (stock === 0 && previousStock > 0) {
      notification = {
        id: `${productId}-${Date.now()}`,
        productId,
        productName,
        type: 'out_of_stock',
        message: `${productName} is now out of stock`,
        timestamp: new Date().toISOString()
      };
    }
    // Restocked
    else if (stock > 0 && previousStock === 0) {
      notification = {
        id: `${productId}-${Date.now()}`,
        productId,
        productName,
        type: 'restocked',
        message: `${productName} is back in stock (${stock} available)`,
        timestamp: new Date().toISOString()
      };
    }
    // Low stock warning
    else if (stock <= lowStockThreshold && previousStock > lowStockThreshold && stock > 0) {
      notification = {
        id: `${productId}-${Date.now()}`,
        productId,
        productName,
        type: 'low_stock',
        message: `${productName} is running low (only ${stock} left)`,
        timestamp: new Date().toISOString()
      };
    }

    return notification;
  }, [stockData]);

  // Memoize mock product names to prevent recreation
  const mockProductNames = useMemo((): Record<string, string> => ({
    '1': 'iPhone 15 Pro',
    '2': 'MacBook Pro M3',
    '3': 'AirPods Pro',
    '4': 'iPad Air',
    '5': 'Apple Watch Series 9'
  }), []);

  // Simulate WebSocket connection
  useEffect(() => {
    if (productIds.length === 0) return;

    let interval: number;
    
    // Simulate connection establishment
    setIsConnected(true);

    // Simulate real-time stock updates every 5-15 seconds
    interval = setInterval(() => {
      if (Math.random() < 0.3) { // 30% chance of update
        const randomProductId = productIds[Math.floor(Math.random() * productIds.length)];
        const update = generateStockUpdate(randomProductId);
        const productName = mockProductNames[randomProductId] || `Product ${randomProductId}`;
        
        setStockData(prev => ({
          ...prev,
          [randomProductId]: update
        }));

        // Generate notification if needed
        const notification = generateNotification(update, productName);
        if (notification) {
          setNotifications(prev => [notification, ...prev.slice(0, 9)]); // Keep last 10 notifications
        }
      }
    }, Math.random() * 10000 + 5000); // 5-15 seconds

    return () => {
      if (interval) clearInterval(interval);
      setIsConnected(false);
    };
  }, [productIds, generateStockUpdate, generateNotification, mockProductNames]);

  // Initialize stock data for tracked products
  useEffect(() => {
    productIds.forEach(productId => {
      if (!stockData[productId]) {
        const initialStock = Math.floor(Math.random() * 50) + 10; // 10-60 initial stock
        setStockData(prev => ({
          ...prev,
          [productId]: {
            productId,
            stock: initialStock,
            lastUpdated: new Date().toISOString(),
            lowStockThreshold: 10
          }
        }));
      }
    });
  }, [productIds]);

  // Get stock for specific product
  const getStock = useCallback((productId: string): number | null => {
    return stockData[productId]?.stock ?? null;
  }, [stockData]);

  // Check if product is low stock
  const isLowStock = useCallback((productId: string): boolean => {
    const data = stockData[productId];
    if (!data) return false;
    return data.stock <= (data.lowStockThreshold ?? 10) && data.stock > 0;
  }, [stockData]);

  // Check if product is out of stock
  const isOutOfStock = useCallback((productId: string): boolean => {
    return stockData[productId]?.stock === 0;
  }, [stockData]);

  // Clear notifications
  const clearNotifications = useCallback(() => {
    setNotifications([]);
  }, []);

  // Remove specific notification
  const removeNotification = useCallback((notificationId: string) => {
    setNotifications(prev => prev.filter(n => n.id !== notificationId));
  }, []);

  return {
    stockData,
    notifications,
    isConnected,
    getStock,
    isLowStock,
    isOutOfStock,
    clearNotifications,
    removeNotification
  };
};

export default useRealTimeStock;