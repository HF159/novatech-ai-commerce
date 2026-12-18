import { useState, useMemo } from 'react';

interface UsePaginationProps {
  totalItems: number;
  itemsPerPage: number;
  initialPage?: number;
}

interface PaginationState {
  currentPage: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPrevPage: boolean;
  startIndex: number;
  endIndex: number;
}

interface PaginationActions {
  goToPage: (page: number) => void;
  nextPage: () => void;
  prevPage: () => void;
  goToFirstPage: () => void;
  goToLastPage: () => void;
}

/**
 * Custom hook for managing pagination state and actions
 * @param totalItems Total number of items
 * @param itemsPerPage Number of items per page
 * @param initialPage Initial page number (1-based)
 * @returns Pagination state and actions
 */
export function usePagination({
  totalItems,
  itemsPerPage,
  initialPage = 1
}: UsePaginationProps): PaginationState & PaginationActions {
  const [currentPage, setCurrentPage] = useState(initialPage);

  const paginationData = useMemo(() => {
    const totalPages = Math.ceil(totalItems / itemsPerPage);
    const validCurrentPage = Math.max(1, Math.min(currentPage, totalPages));
    
    return {
      currentPage: validCurrentPage,
      totalPages,
      hasNextPage: validCurrentPage < totalPages,
      hasPrevPage: validCurrentPage > 1,
      startIndex: (validCurrentPage - 1) * itemsPerPage,
      endIndex: Math.min(validCurrentPage * itemsPerPage, totalItems)
    };
  }, [currentPage, totalItems, itemsPerPage]);

  const goToPage = (page: number) => {
    const validPage = Math.max(1, Math.min(page, paginationData.totalPages));
    setCurrentPage(validPage);
  };

  const nextPage = () => {
    if (paginationData.hasNextPage) {
      setCurrentPage(prev => prev + 1);
    }
  };

  const prevPage = () => {
    if (paginationData.hasPrevPage) {
      setCurrentPage(prev => prev - 1);
    }
  };

  const goToFirstPage = () => setCurrentPage(1);
  const goToLastPage = () => setCurrentPage(paginationData.totalPages);

  return {
    ...paginationData,
    goToPage,
    nextPage,
    prevPage,
    goToFirstPage,
    goToLastPage
  };
}