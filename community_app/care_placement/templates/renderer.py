"""
Template Renderer for CareDecision Pro
Simple template rendering utility for consistent design across pages
"""

import re
from typing import Dict, Any


class TemplateRenderer:
    """Simple template renderer for HTML templates"""
    
    def __init__(self):
        self.templates = {}
    
    def load_template(self, template_name: str, template_content: str):
        """Load a template into memory"""
        self.templates[template_name] = template_content
    
    def render(self, template_name: str, context: Dict[str, Any] = None) -> str:
        """Render a template with the given context"""
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        if context is None:
            context = {}
        
        content = self.templates[template_name]
        
        # Simple variable substitution: {{ variable }}
        for key, value in context.items():
            placeholder = f"{{{{ {key} }}}}"
            content = content.replace(placeholder, str(value))
        
        # Simple block rendering: {% block name %}...{% endblock %}
        # For now, we'll just remove the block markers
        content = re.sub(r'{%\s*block\s+\w+\s*%}(.*?){%\s*endblock\s*%}', r'\1', content, flags=re.DOTALL)
        
        return content


# Global template renderer instance
renderer = TemplateRenderer()


def render_template(template_name: str, context: Dict[str, Any] = None) -> str:
    """Convenience function to render a template"""
    return renderer.render(template_name, context)


def load_base_templates():
    """Load the base templates into the renderer"""
    # Load base_www.html template
    with open('templates/base_www.html', 'r', encoding='utf-8') as f:
        renderer.load_template('base_www', f.read())
    
    # Load base_product.html template
    with open('templates/base_product.html', 'r', encoding='utf-8') as f:
        renderer.load_template('base_product', f.read())


def create_page_from_template(template_name: str, page_content: str, context: Dict[str, Any] = None) -> str:
    """Create a complete page by inserting content into a base template"""
    if context is None:
        context = {}
    
    # Add the page content to the context
    context['content'] = page_content
    
    # Render the template
    return render_template(template_name, context) 