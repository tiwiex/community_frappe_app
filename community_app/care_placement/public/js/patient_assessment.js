// Patient Assessment DocType JavaScript
// Handles client-side logic for Patient Assessment forms

frappe.ui.form.on('Patient Assessment', {
    refresh: function(frm) {
        // Add custom buttons and functionality
        if (frm.doc.docstatus === 1) {
            add_prediction_buttons(frm);
        }
        
        // Show prediction results if available
        if (frm.doc.predicted_care_type) {
            show_prediction_results(frm);
        }
        
        // Show clinical alerts
        if (frm.doc.name) {
            show_clinical_alerts(frm);
        }
    },
    
    onload: function(frm) {
        // Set up field dependencies and validations
        setup_field_dependencies(frm);
    },
    
    validate: function(frm) {
        // Client-side validation
        validate_assessment_scores(frm);
    },
    
    // Trigger prediction when key fields change
    mmse_score: function(frm) {
        if (is_assessment_complete(frm)) {
            suggest_prediction(frm);
        }
    },
    
    adl_score: function(frm) {
        if (is_assessment_complete(frm)) {
            suggest_prediction(frm);
        }
    },
    
    fall_risk: function(frm) {
        if (is_assessment_complete(frm)) {
            suggest_prediction(frm);
        }
    }
});

function add_prediction_buttons(frm) {
    // Add "Make Prediction" button
    if (!frm.doc.predicted_care_type || frm.doc.prediction_status === 'Error') {
        frm.add_custom_button(__('Make Prediction'), function() {
            make_prediction(frm);
        }, __('ML Prediction'));
    }
    
    // Add "Update Prediction" button if prediction exists
    if (frm.doc.predicted_care_type) {
        frm.add_custom_button(__('Update Prediction'), function() {
            update_prediction(frm);
        }, __('ML Prediction'));
    }
    
    // Add "View Similar Cases" button
    frm.add_custom_button(__('Similar Cases'), function() {
        view_similar_cases(frm);
    }, __('Analysis'));
    
    // Add "Assessment Summary" button
    frm.add_custom_button(__('Assessment Summary'), function() {
        show_assessment_summary(frm);
    }, __('Analysis'));
}

function make_prediction(frm) {
    if (!is_assessment_complete(frm)) {
        frappe.msgprint({
            title: __('Incomplete Assessment'),
            message: __('Please complete all required fields before making a prediction.'),
            indicator: 'orange'
        });
        return;
    }
    
    frappe.call({
        method: 'care_placement.care_placement.doctype.patient_assessment.patient_assessment.make_prediction',
        args: {
            doc_name: frm.doc.name
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                frappe.show_alert({
                    message: r.message.message,
                    indicator: 'green'
                });
                frm.reload_doc();
            } else {
                frappe.msgprint({
                    title: __('Prediction Failed'),
                    message: r.message ? r.message.message : __('An error occurred while making the prediction.'),
                    indicator: 'red'
                });
            }
        }
    });
}

function update_prediction(frm) {
    frappe.call({
        method: 'care_placement.care_placement.doctype.patient_assessment.patient_assessment.update_prediction',
        args: {
            doc_name: frm.doc.name
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                frappe.show_alert({
                    message: __('Prediction updated successfully'),
                    indicator: 'green'
                });
                frm.reload_doc();
            } else {
                frappe.msgprint({
                    title: __('Update Failed'),
                    message: r.message ? r.message.message : __('An error occurred while updating the prediction.'),
                    indicator: 'red'
                });
            }
        }
    });
}

function show_prediction_results(frm) {
    if (!frm.doc.predicted_care_type) return;
    
    const prediction_html = `
        <div class="prediction-results" style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0;">
            <h5 style="color: #2e7d32; margin-bottom: 10px;">
                <i class="fa fa-brain"></i> ML Prediction Results
            </h5>
            <div class="row">
                <div class="col-md-6">
                    <strong>Recommended Care Type:</strong><br>
                    <span style="font-size: 16px; color: #1976d2;">${frm.doc.predicted_care_type.replace('_', ' ')}</span>
                </div>
                <div class="col-md-6">
                    <strong>Confidence Level:</strong><br>
                    <span style="font-size: 16px; color: ${frm.doc.prediction_confidence >= 80 ? '#4caf50' : frm.doc.prediction_confidence >= 60 ? '#ff9800' : '#f44336'};">
                        ${frm.doc.prediction_confidence}%
                    </span>
                </div>
            </div>
            <div style="margin-top: 10px;">
                <small class="text-muted">
                    Prediction made on ${frappe.datetime.str_to_user(frm.doc.prediction_date)} 
                    using model version ${frm.doc.model_version}
                </small>
            </div>
        </div>
    `;
    
    frm.set_df_property('prediction_status', 'description', prediction_html);
}

function show_clinical_alerts(frm) {
    frappe.call({
        method: 'care_placement.care_placement.doctype.patient_assessment.patient_assessment.get_assessment_summary',
        args: {
            doc_name: frm.doc.name
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                const summary = r.message.summary;
                
                if (summary.alerts && summary.alerts.length > 0) {
                    const alerts_html = `
                        <div class="clinical-alerts" style="background: #fff3cd; border: 1px solid #ffeaa7; padding: 10px; border-radius: 5px; margin: 10px 0;">
                            <h6 style="color: #856404; margin-bottom: 8px;">
                                <i class="fa fa-exclamation-triangle"></i> Clinical Alerts
                            </h6>
                            <ul style="margin: 0; padding-left: 20px;">
                                ${summary.alerts.map(alert => `<li style="color: #856404;">${alert}</li>`).join('')}
                            </ul>
                        </div>
                    `;
                    
                    frm.set_df_property('priority', 'description', alerts_html);
                }
            }
        }
    });
}

function view_similar_cases(frm) {
    frappe.call({
        method: 'care_placement.care_placement.doctype.patient_assessment.patient_assessment.get_similar_cases',
        args: {
            doc_name: frm.doc.name,
            limit: 5
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                const similar_cases = r.message.similar_cases;
                
                if (similar_cases.length === 0) {
                    frappe.msgprint(__('No similar cases found.'));
                    return;
                }
                
                const dialog = new frappe.ui.Dialog({
                    title: __('Similar Patient Cases'),
                    fields: [
                        {
                            fieldtype: 'HTML',
                            fieldname: 'similar_cases_html'
                        }
                    ]
                });
                
                const cases_html = similar_cases.map(case_data => `
                    <div style="border: 1px solid #ddd; padding: 10px; margin: 5px 0; border-radius: 5px;">
                        <strong>${case_data.patient_name}</strong> (Age: ${case_data.age})<br>
                        MMSE: ${case_data.mmse_score}, Complexity: ${case_data.care_complexity_index}<br>
                        <span style="color: #1976d2;">Predicted: ${case_data.predicted_care_type}</span>
                        <span style="color: #4caf50;">(${case_data.prediction_confidence}% confidence)</span>
                    </div>
                `).join('');
                
                dialog.fields_dict.similar_cases_html.$wrapper.html(cases_html);
                dialog.show();
            }
        }
    });
}

function show_assessment_summary(frm) {
    frappe.call({
        method: 'care_placement.care_placement.doctype.patient_assessment.patient_assessment.get_assessment_summary',
        args: {
            doc_name: frm.doc.name
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                const summary = r.message.summary;
                
                const dialog = new frappe.ui.Dialog({
                    title: __('Assessment Summary'),
                    fields: [
                        {
                            fieldtype: 'HTML',
                            fieldname: 'summary_html'
                        }
                    ]
                });
                
                const summary_html = `
                    <div class="assessment-summary">
                        <div class="row">
                            <div class="col-md-6">
                                <h6>Risk Assessment</h6>
                                <p><strong>Risk Level:</strong> ${summary.risk_level}</p>
                                <p><strong>Priority:</strong> ${summary.priority}</p>
                                <p><strong>Complexity Score:</strong> ${summary.complexity_score}</p>
                                <p><strong>Functional Dependency:</strong> ${summary.functional_dependency}</p>
                            </div>
                            <div class="col-md-6">
                                <h6>Prediction</h6>
                                <p>${summary.prediction}</p>
                            </div>
                        </div>
                        ${summary.alerts && summary.alerts.length > 0 ? `
                            <div style="margin-top: 15px;">
                                <h6>Clinical Alerts</h6>
                                <ul>
                                    ${summary.alerts.map(alert => `<li>${alert}</li>`).join('')}
                                </ul>
                            </div>
                        ` : ''}
                    </div>
                `;
                
                dialog.fields_dict.summary_html.$wrapper.html(summary_html);
                dialog.show();
            }
        }
    });
}

function setup_field_dependencies(frm) {
    // Set up field dependencies and auto-calculations
    // This could include showing/hiding fields based on other field values
}

function validate_assessment_scores(frm) {
    // Client-side validation for assessment scores
    const validations = [
        { field: 'mmse_score', min: 0, max: 30, name: 'MMSE Score' },
        { field: 'moca_score', min: 0, max: 30, name: 'MoCA Score' },
        { field: 'adl_score', min: 0, max: 6, name: 'ADL Score' },
        { field: 'iadl_score', min: 0, max: 8, name: 'IADL Score' },
        { field: 'gds_score', min: 0, max: 15, name: 'GDS Score' }
    ];
    
    for (let validation of validations) {
        const value = frm.doc[validation.field];
        if (value !== undefined && value !== null) {
            if (value < validation.min || value > validation.max) {
                frappe.msgprint(`${validation.name} must be between ${validation.min} and ${validation.max}`);
                frappe.validated = false;
                return false;
            }
        }
    }
    
    return true;
}

function is_assessment_complete(frm) {
    const required_fields = [
        'age', 'gender', 'mmse_score', 'moca_score', 'adl_score', 'iadl_score',
        'mobility', 'fall_risk', 'gds_score', 'social_support', 'living_situation',
        'primary_diagnosis', 'comorbidities'
    ];
    
    for (let field of required_fields) {
        if (!frm.doc[field] && frm.doc[field] !== 0) {
            return false;
        }
    }
    
    return true;
}

function suggest_prediction(frm) {
    if (frm.doc.prediction_status !== 'Completed') {
        frappe.show_alert({
            message: __('Assessment updated. Consider making a new prediction.'),
            indicator: 'blue'
        });
    }
}
