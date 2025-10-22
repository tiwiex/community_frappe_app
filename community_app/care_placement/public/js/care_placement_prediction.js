// Care Placement Prediction DocType JavaScript
// Handles client-side logic for Care Placement Prediction records

frappe.ui.form.on('Care Placement Prediction', {
    refresh: function(frm) {
        // Add custom buttons and functionality
        add_prediction_buttons(frm);
        
        // Show prediction visualization
        if (frm.doc.probabilities) {
            show_prediction_visualization(frm);
        }
        
        // Show feature contributions
        if (frm.doc.feature_contributions) {
            show_feature_contributions(frm);
        }
    },
    
    onload: function(frm) {
        // Set up form layout and styling
        setup_form_layout(frm);
    }
});

function add_prediction_buttons(frm) {
    // Add "View Patient Assessment" button
    if (frm.doc.patient_assessment) {
        frm.add_custom_button(__('View Assessment'), function() {
            frappe.set_route('Form', 'Patient Assessment', frm.doc.patient_assessment);
        });
    }
    
    // Add "Model Info" button
    frm.add_custom_button(__('Model Information'), function() {
        show_model_info(frm);
    }, __('Analysis'));
    
    // Add "Export Results" button
    frm.add_custom_button(__('Export Results'), function() {
        export_prediction_results(frm);
    }, __('Actions'));
}

function show_prediction_visualization(frm) {
    if (!frm.doc.probabilities) return;
    
    try {
        const probabilities = JSON.parse(frm.doc.probabilities);
        
        // Create probability visualization
        const chart_html = create_probability_chart(probabilities);
        
        frm.set_df_property('probabilities', 'description', chart_html);
    } catch (e) {
        console.error('Error parsing probabilities:', e);
    }
}

function create_probability_chart(probabilities) {
    const care_types = Object.keys(probabilities);
    const values = Object.values(probabilities);
    
    // Create a simple bar chart using HTML/CSS
    const max_value = Math.max(...values);
    
    const bars_html = care_types.map((type, index) => {
        const percentage = (values[index] * 100).toFixed(1);
        const bar_width = (values[index] / max_value) * 100;
        
        const color = get_care_type_color(type);
        
        return `
            <div style="margin: 8px 0;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">
                    <span style="font-weight: 500;">${type}</span>
                    <span style="font-weight: bold; color: ${color};">${percentage}%</span>
                </div>
                <div style="background: #f0f0f0; height: 20px; border-radius: 10px; overflow: hidden;">
                    <div style="background: ${color}; height: 100%; width: ${bar_width}%; transition: width 0.3s ease;"></div>
                </div>
            </div>
        `;
    }).join('');
    
    return `
        <div class="prediction-chart" style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0;">
            <h6 style="color: #2e7d32; margin-bottom: 15px;">
                <i class="fa fa-chart-bar"></i> Prediction Probabilities
            </h6>
            ${bars_html}
        </div>
    `;
}

function get_care_type_color(care_type) {
    const colors = {
        'Independent Living': '#4CAF50',
        'Home Care': '#2196F3',
        'Assisted Living': '#FF9800',
        'Memory Care': '#9C27B0',
        'Skilled Nursing': '#F44336'
    };
    
    return colors[care_type] || '#757575';
}

function show_feature_contributions(frm) {
    if (!frm.doc.feature_contributions) return;
    
    try {
        const contributions = JSON.parse(frm.doc.feature_contributions);
        
        if (contributions.length === 0) return;
        
        const contributions_html = create_contributions_chart(contributions);
        
        frm.set_df_property('feature_contributions', 'description', contributions_html);
    } catch (e) {
        console.error('Error parsing feature contributions:', e);
    }
}

function create_contributions_chart(contributions) {
    // Sort by importance
    const sorted_contributions = contributions.sort((a, b) => b.importance - a.importance);
    
    const max_importance = Math.max(...sorted_contributions.map(c => c.importance));
    
    const bars_html = sorted_contributions.map(contrib => {
        const bar_width = (contrib.importance / max_importance) * 100;
        const importance_percentage = (contrib.importance * 100).toFixed(1);
        
        return `
            <div style="margin: 8px 0;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">
                    <span style="font-weight: 500;">${format_feature_name(contrib.feature)}</span>
                    <span style="font-weight: bold; color: #1976d2;">${importance_percentage}%</span>
                </div>
                <div style="background: #f0f0f0; height: 16px; border-radius: 8px; overflow: hidden;">
                    <div style="background: linear-gradient(90deg, #1976d2, #42a5f5); height: 100%; width: ${bar_width}%; transition: width 0.3s ease;"></div>
                </div>
                <small style="color: #666;">Value: ${contrib.value}</small>
            </div>
        `;
    }).join('');
    
    return `
        <div class="feature-contributions" style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0;">
            <h6 style="color: #2e7d32; margin-bottom: 15px;">
                <i class="fa fa-cogs"></i> Key Contributing Factors
            </h6>
            ${bars_html}
            <small class="text-muted" style="margin-top: 10px; display: block;">
                These factors had the most influence on the prediction result.
            </small>
        </div>
    `;
}

function format_feature_name(feature_name) {
    // Convert feature names to more readable format
    const name_mappings = {
        'mmse_score': 'MMSE Score',
        'adl_score': 'ADL Score',
        'iadl_score': 'IADL Score',
        'gds_score': 'GDS Score',
        'moca_score': 'MoCA Score',
        'functional_dependency': 'Functional Dependency',
        'care_complexity_index': 'Care Complexity',
        'age': 'Age',
        'comorbidities': 'Comorbidities'
    };
    
    return name_mappings[feature_name] || feature_name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

function show_model_info(frm) {
    frappe.call({
        method: 'care_placement.ml_predictor.get_model_info',
        callback: function(r) {
            if (r.message && r.message.success) {
                const model_info = r.message.model_info;
                
                const dialog = new frappe.ui.Dialog({
                    title: __('ML Model Information'),
                    fields: [
                        {
                            fieldtype: 'HTML',
                            fieldname: 'model_info_html'
                        }
                    ]
                });
                
                const info_html = `
                    <div class="model-info">
                        <table class="table table-bordered">
                            <tr>
                                <td><strong>Model Type</strong></td>
                                <td>${model_info.model_type}</td>
                            </tr>
                            <tr>
                                <td><strong>Version</strong></td>
                                <td>${model_info.version}</td>
                            </tr>
                            <tr>
                                <td><strong>Feature Count</strong></td>
                                <td>${model_info.feature_count}</td>
                            </tr>
                            <tr>
                                <td><strong>Care Types</strong></td>
                                <td>${model_info.classes.join(', ')}</td>
                            </tr>
                            <tr>
                                <td><strong>Status</strong></td>
                                <td>
                                    <span class="indicator ${model_info.model_loaded ? 'green' : 'red'}">
                                        ${model_info.model_loaded ? 'Loaded' : 'Not Loaded'}
                                    </span>
                                </td>
                            </tr>
                        </table>
                    </div>
                `;
                
                dialog.fields_dict.model_info_html.$wrapper.html(info_html);
                dialog.show();
            } else {
                frappe.msgprint({
                    title: __('Error'),
                    message: __('Could not retrieve model information.'),
                    indicator: 'red'
                });
            }
        }
    });
}

function export_prediction_results(frm) {
    // Create exportable data
    const export_data = {
        patient_name: frm.doc.patient_name,
        prediction_date: frm.doc.prediction_date,
        predicted_care_type: frm.doc.predicted_care_type,
        confidence_score: frm.doc.confidence_score,
        model_version: frm.doc.model_version,
        probabilities: frm.doc.probabilities ? JSON.parse(frm.doc.probabilities) : {},
        feature_contributions: frm.doc.feature_contributions ? JSON.parse(frm.doc.feature_contributions) : []
    };
    
    // Convert to CSV format
    const csv_content = create_csv_export(export_data);
    
    // Download file
    const blob = new Blob([csv_content], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `prediction_${frm.doc.name}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    frappe.show_alert({
        message: __('Prediction results exported successfully'),
        indicator: 'green'
    });
}

function create_csv_export(data) {
    let csv = 'Field,Value\n';
    csv += `Patient Name,${data.patient_name}\n`;
    csv += `Prediction Date,${data.prediction_date}\n`;
    csv += `Predicted Care Type,${data.predicted_care_type}\n`;
    csv += `Confidence Score,${data.confidence_score}%\n`;
    csv += `Model Version,${data.model_version}\n\n`;
    
    csv += 'Care Type Probabilities\n';
    for (const [type, prob] of Object.entries(data.probabilities)) {
        csv += `${type},${(prob * 100).toFixed(2)}%\n`;
    }
    
    csv += '\nFeature Contributions\n';
    csv += 'Feature,Importance,Value\n';
    for (const contrib of data.feature_contributions) {
        csv += `${contrib.feature},${(contrib.importance * 100).toFixed(2)}%,${contrib.value}\n`;
    }
    
    return csv;
}

function setup_form_layout(frm) {
    // Add custom styling or layout modifications
    if (frm.doc.status === 'Active') {
        frm.dashboard.add_indicator(__('Active Prediction'), 'green');
    }
}
