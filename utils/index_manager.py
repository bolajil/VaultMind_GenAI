"""
Index Manager Utility for VaultMind
Shared utility for managing knowledge base indexes across all tabs
"""

import os
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional

class IndexManager:
    """Centralized index management for VaultMind"""
    
    def __init__(self):
        self.indexes_dir = Path("indexes")
        self.indexes_dir.mkdir(exist_ok=True)
    
    def get_available_indexes(self) -> List[str]:
        """Get list of all available indexes"""
        indexes = ["General Knowledge Base", "Technical Documentation", "Company Policies", "Product Manuals"]
        
        # Add actual stored indexes
        if self.indexes_dir.exists():
            for index_path in self.indexes_dir.iterdir():
                if index_path.is_dir() and (index_path / "metadata.json").exists():
                    # Load metadata to get proper display name
                    try:
                        with open(index_path / "metadata.json", "r") as f:
                            metadata = json.load(f)
                            display_name = metadata.get("name", index_path.name.replace("_", " ").title())
                            if display_name not in indexes:
                                indexes.append(display_name)
                    except:
                        # Fallback to directory name
                        display_name = index_path.name.replace("_", " ").title()
                        if display_name not in indexes:
                            indexes.append(display_name)
        
        return indexes
    
    def get_index_metadata(self, index_name: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        metadata_path = self.indexes_dir / clean_name / "metadata.json"
        
        if metadata_path.exists():
            try:
                with open(metadata_path, "r") as f:
                    return json.load(f)
            except:
                pass
        
        # Return mock metadata for default indexes
        return {
            "name": index_name,
            "created": time.time() - 86400,  # 1 day ago
            "documents": 50,
            "total_chunks": 750,
            "files": ["sample_documents.pdf"],
            "settings": {
                "chunk_size": 800,
                "overlap": 100,
                "chunking_type": "Standard"
            }
        }
    
    def get_index_chunks(self, index_name: str) -> List[Dict[str, Any]]:
        """Get chunks for a specific index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        chunks_path = self.indexes_dir / clean_name / "chunks.json"
        
        if chunks_path.exists():
            try:
                with open(chunks_path, "r") as f:
                    return json.load(f)
            except:
                pass
        
        # Return mock chunks for default indexes
        return [
            {
                "id": f"{index_name}_chunk_{i}",
                "source": f"sample_doc_{i}.pdf",
                "content": f"Sample content chunk {i} from {index_name}",
                "metadata": {"page": i, "section": f"Section {i}"}
            }
            for i in range(1, 6)
        ]
    
    def search_indexes(self, query: str, selected_indexes: List[str], top_k: int = 5) -> Dict[str, Any]:
        """Search across selected indexes"""
        all_results = []
        
        for index_name in selected_indexes:
            chunks = self.get_index_chunks(index_name)
            metadata = self.get_index_metadata(index_name)
            
            # Mock search scoring
            for i, chunk in enumerate(chunks[:top_k]):
                score = 0.95 - (i * 0.1) - (len(selected_indexes) * 0.05)
                all_results.append({
                    "content": chunk["content"],
                    "source": chunk["source"],
                    "score": max(score, 0.1),
                    "index": index_name,
                    "metadata": chunk["metadata"]
                })
        
        # Sort by score and limit results
        all_results.sort(key=lambda x: x["score"], reverse=True)
        return {
            "results": all_results[:top_k],
            "total_indexes": len(selected_indexes),
            "total_chunks": sum([self.get_index_metadata(idx)["total_chunks"] for idx in selected_indexes])
        }
    
    def get_index_statistics(self) -> Dict[str, Any]:
        """Get overall index statistics"""
        indexes = self.get_available_indexes()
        total_docs = 0
        total_chunks = 0
        total_size = 0
        
        for index_name in indexes:
            metadata = self.get_index_metadata(index_name)
            total_docs += metadata.get("documents", 0)
            total_chunks += metadata.get("total_chunks", 0)
        
        return {
            "total_indexes": len(indexes),
            "total_documents": total_docs,
            "total_chunks": total_chunks,
            "indexes": indexes
        }
    
    def create_index_directory(self, index_name: str) -> Path:
        """Create directory for new index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        index_path = self.indexes_dir / clean_name
        index_path.mkdir(exist_ok=True)
        return index_path
    
    def save_index_metadata(self, index_name: str, metadata: Dict[str, Any]):
        """Save metadata for an index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        metadata_path = self.indexes_dir / clean_name / "metadata.json"
        
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
    
    def save_index_chunks(self, index_name: str, chunks: List[Dict[str, Any]]):
        """Save chunks for an index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        chunks_path = self.indexes_dir / clean_name / "chunks.json"
        
        with open(chunks_path, "w") as f:
            json.dump(chunks, f, indent=2)
    
    def get_index_storage_path(self, index_name: str) -> str:
        """Get the storage path for a specific index"""
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        index_path = self.indexes_dir / clean_name
        return str(index_path.absolute())
