from modules.category.models import Category


class CategoryService:
    
    @staticmethod
    def create_category(name, description):
        """Create a new category"""
        if Category.objects.filter(name=name).exists():
            raise ValueError("Category with this name already exists")
        
        category = Category.objects.create(
            name=name,
            description=description
        )
        return category
    
    @staticmethod
    def get_all_categories():
        """Get all categories"""
        return Category.objects.all()
    
    @staticmethod
    def get_category_by_id(category_id):
        """Get category by ID"""
        try:
            return Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ValueError("Category not found")
    
    @staticmethod
    def update_category(category_id, name=None, description=None):
        """Update category"""
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ValueError("Category not found")
        
        if name and name != category.name:
            if Category.objects.filter(name=name).exists():
                raise ValueError("Category with this name already exists")
            category.name = name
        
        if description is not None:
            category.description = description
        
        category.save()
        return category
    
    @staticmethod
    def delete_category(category_id):
        """Delete category"""
        try:
            category = Category.objects.get(id=category_id)
            category.delete()
            return True
        except Category.DoesNotExist:
            raise ValueError("Category not found")