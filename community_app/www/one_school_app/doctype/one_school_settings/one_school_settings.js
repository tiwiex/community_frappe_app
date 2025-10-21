frappe.ui.form.on('One School Settings', {
    refresh: function(frm) {
        // Add Video by ID button
        frm.add_custom_button(__('Add Video by ID'), function() {
            frappe.prompt([
                {
                    label: __('YouTube Video ID'),
                    fieldname: 'video_id',
                    fieldtype: 'Data',
                    reqd: 1,
                    description: __('Enter a YouTube video ID (e.g., dQw4w9WgXcQ)')
                },
                {
                    label: __('Category'),
                    fieldname: 'category',
                    fieldtype: 'Select',
                    options: 'Education\nNGO\nAfrica\nSchool Development\nTechnology\nOther',
                    default: 'Education'
                }
            ], function(values) {
                frappe.call({
                    method: 'one_app.one_school_app.utils.youtube_fetcher.add_video_by_id',
                    args: {
                        video_id: values.video_id,
                        category: values.category
                    },
                    freeze: true,
                    freeze_message: __('Adding video...'),
                    callback: function(r) {
                        if (r.message) {
                            frappe.msgprint({
                                title: __('Add Video'),
                                indicator: r.message.status,
                                message: r.message.message
                            });
                        }
                    }
                });
            }, __('Add Video'), __('Add'));
        }, __('Actions'));
        
        // Fetch YouTube videos button
        frm.add_custom_button(__('Fetch YouTube Videos'), function() {
            frappe.call({
                method: 'one_app.one_school_app.utils.youtube_fetcher.fetch_videos_for_africa_education',
                freeze: true,
                freeze_message: __('Fetching videos from YouTube...'),
                callback: function(r) {
                    if (r.message) {
                        let message = '';
                        if (Array.isArray(r.message.results)) {
                            message = r.message.results.map(result => result.message).join('<br>');
                        } else {
                            message = r.message.message || 'Videos fetched successfully';
                        }
                        
                        // Add debug info if available
                        if (r.message.debug && r.message.debug.length > 0) {
                            message += '<br><br><details><summary>Debug Information</summary><pre>';
                            message += r.message.debug.join('<br>');
                            message += '</pre></details>';
                        }
                        
                        frappe.msgprint({
                            title: __('YouTube Videos'),
                            indicator: r.message.status,
                            message: message
                        });
                    }
                }
            });
        }, __('Actions'));
    }
});
