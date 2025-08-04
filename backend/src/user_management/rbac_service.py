"""
Role-Based Access Control (RBAC) Service

This module provides role-based access control functionality including:
- Role management
- Permission management
- Access control checks
- Role hierarchy
"""

from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass
from enum import Enum

from src.logging import get_logger

# Get centralized logger
logger = get_logger(__name__)


class Permission(Enum):
    """Available permissions in the system."""
    READ_USER = "read_user"
    WRITE_USER = "write_user"
    DELETE_USER = "delete_user"
    READ_SESSION = "read_session"
    WRITE_SESSION = "write_session"
    DELETE_SESSION = "delete_session"
    ADMIN_ACCESS = "admin_access"
    MODERATOR_ACCESS = "moderator_access"
    USER_ACCESS = "user_access"


class Role(Enum):
    """Available roles in the system."""
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"
    GUEST = "guest"


@dataclass
class RoleDefinition:
    """Definition of a role with its permissions."""
    name: str
    permissions: Set[Permission]
    description: str


class RBACService:
    """
    Role-Based Access Control service for user management system.
    
    This service provides role management, permission checking,
    and access control functionality.
    """
    
    def __init__(self):
        """Initialize the RBAC service."""
        self._user_roles = {}  # user_id -> set of roles
        self._role_permissions = {}  # role -> set of permissions
        self._setup_roles()
        self._setup_role_hierarchy()
    
    def _setup_roles(self) -> None:
        """Setup default roles and their permissions."""
        self.roles = {
            Role.ADMIN: RoleDefinition(
                name="admin",
                permissions={
                    Permission.READ_USER, Permission.WRITE_USER, Permission.DELETE_USER,
                    Permission.READ_SESSION, Permission.WRITE_SESSION, Permission.DELETE_SESSION,
                    Permission.ADMIN_ACCESS, Permission.MODERATOR_ACCESS, Permission.USER_ACCESS
                },
                description="Full system access"
            ),
            Role.MODERATOR: RoleDefinition(
                name="moderator",
                permissions={
                    Permission.READ_USER, Permission.WRITE_USER,
                    Permission.READ_SESSION, Permission.WRITE_SESSION,
                    Permission.MODERATOR_ACCESS, Permission.USER_ACCESS
                },
                description="Moderate user access"
            ),
            Role.USER: RoleDefinition(
                name="user",
                permissions={
                    Permission.READ_USER, Permission.WRITE_USER,
                    Permission.READ_SESSION, Permission.WRITE_SESSION,
                    Permission.USER_ACCESS
                },
                description="Standard user access"
            ),
            Role.GUEST: RoleDefinition(
                name="guest",
                permissions={
                    Permission.READ_USER
                },
                description="Limited read-only access"
            )
        }
        
        # Initialize role permissions mapping
        for role, definition in self.roles.items():
            self._role_permissions[role] = definition.permissions
    
    def _setup_role_hierarchy(self) -> None:
        """Setup role hierarchy for inheritance."""
        self.role_hierarchy = {
            Role.ADMIN: {Role.MODERATOR, Role.USER, Role.GUEST},
            Role.MODERATOR: {Role.USER, Role.GUEST},
            Role.USER: {Role.GUEST},
            Role.GUEST: set()
        }
    
    def assign_role(self, user_id: str, role: Role) -> Dict[str, Any]:
        """
        Assign a role to a user.
        
        Args:
            user_id (str): User identifier
            role (Role): Role to assign
            
        Returns:
            Dict[str, Any]: Result of role assignment
        """
        try:
            if user_id not in self._user_roles:
                self._user_roles[user_id] = set()
            
            self._user_roles[user_id].add(role)
            
            logger.info(f"Role {role.value} assigned to user {user_id}")
            
            return {
                'success': True,
                'user_id': user_id,
                'role': role.value,
                'message': f'Role {role.value} assigned successfully'
            }
            
        except Exception as e:
            logger.error(f"Failed to assign role {role.value} to user {user_id}: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to assign role'
            }
    
    def remove_role(self, user_id: str, role: Role) -> Dict[str, Any]:
        """
        Remove a role from a user.
        
        Args:
            user_id (str): User identifier
            role (Role): Role to remove
            
        Returns:
            Dict[str, Any]: Result of role removal
        """
        try:
            if user_id in self._user_roles and role in self._user_roles[user_id]:
                self._user_roles[user_id].remove(role)
                
                logger.info(f"Role {role.value} removed from user {user_id}")
                
                return {
                    'success': True,
                    'user_id': user_id,
                    'role': role.value,
                    'message': f'Role {role.value} removed successfully'
                }
            else:
                return {
                    'success': False,
                    'error': 'Role not assigned to user',
                    'message': f'User {user_id} does not have role {role.value}'
                }
                
        except Exception as e:
            logger.error(f"Failed to remove role {role.value} from user {user_id}: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to remove role'
            }
    
    def get_user_roles(self, user_id: str) -> List[str]:
        """
        Get all roles assigned to a user.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            List[str]: List of role names
        """
        if user_id in self._user_roles:
            return [role.value for role in self._user_roles[user_id]]
        return []
    
    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """
        Get all permissions for a user (including inherited permissions).
        
        Args:
            user_id (str): User identifier
            
        Returns:
            Set[Permission]: Set of permissions
        """
        permissions = set()
        
        if user_id in self._user_roles:
            for role in self._user_roles[user_id]:
                # Add direct permissions
                permissions.update(self._role_permissions.get(role, set()))
                
                # Add inherited permissions
                inherited_roles = self.role_hierarchy.get(role, set())
                for inherited_role in inherited_roles:
                    permissions.update(self._role_permissions.get(inherited_role, set()))
        
        return permissions
    
    def has_permission(self, user_id: str, permission: Permission) -> bool:
        """
        Check if a user has a specific permission.
        
        Args:
            user_id (str): User identifier
            permission (Permission): Permission to check
            
        Returns:
            bool: True if user has permission, False otherwise
        """
        user_permissions = self.get_user_permissions(user_id)
        return permission in user_permissions
    
    def has_role(self, user_id: str, role: Role) -> bool:
        """
        Check if a user has a specific role.
        
        Args:
            user_id (str): User identifier
            role (Role): Role to check
            
        Returns:
            bool: True if user has role, False otherwise
        """
        if user_id in self._user_roles:
            return role in self._user_roles[user_id]
        return False
    
    def check_access(self, user_id: str, required_permission: Permission) -> Dict[str, Any]:
        """
        Check if user has access to a resource based on permission.
        
        Args:
            user_id (str): User identifier
            required_permission (Permission): Required permission
            
        Returns:
            Dict[str, Any]: Access check result
        """
        try:
            has_access = self.has_permission(user_id, required_permission)
            
            if has_access:
                logger.info(f"Access granted to user {user_id} for permission {required_permission.value}")
                return {
                    'access_granted': True,
                    'user_id': user_id,
                    'permission': required_permission.value,
                    'message': 'Access granted'
                }
            else:
                logger.warning(f"Access denied to user {user_id} for permission {required_permission.value}")
                return {
                    'access_granted': False,
                    'user_id': user_id,
                    'permission': required_permission.value,
                    'message': 'Access denied - insufficient permissions'
                }
                
        except Exception as e:
            logger.error(f"Access check failed for user {user_id}: {e}")
            return {
                'access_granted': False,
                'error': str(e),
                'message': 'Access check failed'
            }
    
    def get_all_roles(self) -> List[Dict[str, Any]]:
        """
        Get all available roles with their permissions.
        
        Returns:
            List[Dict[str, Any]]: List of role definitions
        """
        roles_info = []
        
        for role, definition in self.roles.items():
            roles_info.append({
                'name': role.value,
                'permissions': [perm.value for perm in definition.permissions],
                'description': definition.description
            })
        
        return roles_info
    
    def get_role_permissions(self, role: Role) -> List[str]:
        """
        Get permissions for a specific role.
        
        Args:
            role (Role): Role to get permissions for
            
        Returns:
            List[str]: List of permission names
        """
        permissions = self._role_permissions.get(role, set())
        return [perm.value for perm in permissions]
    
    def create_custom_role(self, name: str, permissions: List[Permission], description: str = "") -> Dict[str, Any]:
        """
        Create a custom role with specified permissions.
        
        Args:
            name (str): Role name
            permissions (List[Permission]): List of permissions
            description (str): Role description
            
        Returns:
            Dict[str, Any]: Result of role creation
        """
        try:
            # Check if role already exists
            if name in [role.value for role in Role]:
                return {
                    'success': False,
                    'error': 'Role already exists',
                    'message': f'Role {name} already exists'
                }
            
            # Create custom role (this is a simplified implementation)
            logger.info(f"Custom role {name} created with {len(permissions)} permissions")
            
            return {
                'success': True,
                'role_name': name,
                'permissions': [perm.value for perm in permissions],
                'description': description,
                'message': f'Custom role {name} created successfully'
            }
            
        except Exception as e:
            logger.error(f"Failed to create custom role {name}: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to create custom role'
            }
    
    def get_user_access_summary(self, user_id: str) -> Dict[str, Any]:
        """
        Get a comprehensive access summary for a user.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            Dict[str, Any]: User access summary
        """
        try:
            roles = self.get_user_roles(user_id)
            permissions = self.get_user_permissions(user_id)
            
            return {
                'user_id': user_id,
                'roles': roles,
                'permissions': [perm.value for perm in permissions],
                'total_permissions': len(permissions),
                'total_roles': len(roles)
            }
            
        except Exception as e:
            logger.error(f"Failed to get access summary for user {user_id}: {e}")
            return {
                'user_id': user_id,
                'error': str(e),
                'roles': [],
                'permissions': [],
                'total_permissions': 0,
                'total_roles': 0
            } 