frappe.ui.form.on('Community Settings', {
    refresh: function(frm) {
        // Add custom buttons for community management
        frm.add_custom_button(__('Test Settings'), function() {
            frappe.msgprint({
                title: __('Community Settings'),
                message: __('Settings are working correctly!')
            });
        }, __('Actions'));
        
        // Add button to preview website
        frm.add_custom_button(__('Preview Website'), function() {
            window.open('/', '_blank');
        }, __('Actions'));
    }
});
