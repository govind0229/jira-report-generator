"""
Report generation module for creating PowerPoint and PDF reports.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend for thread safety
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import io
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


class ReportGenerator:
    def __init__(self, output_dir='reports'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Set up mild, professional color scheme for better readability
        self.colors = {
            'primary': RGBColor(79, 109, 245),      # Softer blue
            'secondary': RGBColor(139, 146, 255),   # Light purple
            'accent': RGBColor(52, 168, 83),        # Gentle green
            'success': RGBColor(72, 187, 120),      # Soft emerald
            'warning': RGBColor(251, 191, 36),      # Mild amber
            'danger': RGBColor(248, 113, 113),      # Soft red
            'info': RGBColor(96, 165, 250),         # Light blue
            'dark': RGBColor(55, 65, 81),           # Soft dark gray
            'gray': RGBColor(107, 114, 128),        # Medium gray
            'light': RGBColor(249, 250, 251),       # Very light gray
            'white': RGBColor(255, 255, 255),       # Pure white
            'gradient_start': RGBColor(129, 140, 248), # Soft gradient purple
            'gradient_end': RGBColor(96, 165, 250),    # Soft gradient blue
        }
        
        # Mild chart colors for better visual comfort
        self.chart_colors = [
            '#6366F1', '#A78BFA', '#34D399', '#F87171', 
            '#FB923C', '#38BDF8', '#F472B6', '#A78BFA'
        ]
        
        # Configure matplotlib style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def _create_chart(self, chart_type, data, title, save_path):
        """Create modern, attractive charts for reports"""
        plt.figure(figsize=(12, 8))
        
        # Modern styling
        plt.rcParams.update({
            'font.family': 'sans-serif',
            'font.sans-serif': ['Inter', 'SF Pro Display', 'Segoe UI', 'Arial'],
            'axes.spines.top': False,
            'axes.spines.right': False,
            'axes.grid': True,
            'grid.alpha': 0.3,
            'figure.facecolor': 'white',
            'axes.facecolor': '#FAFAFA'
        })
        
        if chart_type == 'pie':
            # Modern pie chart with shadow and explosion
            _, _, autotexts = plt.pie(
                data.values(), 
                labels=data.keys(), 
                autopct='%1.1f%%',
                colors=self.chart_colors[:len(data)],
                explode=[0.05] * len(data),  # Slight explosion for modern look
                shadow=True,
                startangle=90,
                textprops={'fontsize': 12, 'fontweight': 'bold'}
            )
            
            # Style the percentage text
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
        
        elif chart_type == 'bar':
            bars = plt.bar(data.keys(), data.values(), 
                          color=self.chart_colors[:len(data)],
                          alpha=0.8, edgecolor='white', linewidth=2)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom',
                        fontweight='bold', fontsize=10)
            
            plt.xticks(rotation=45, ha='right')
            
        elif chart_type == 'horizontal_bar':
            bars = plt.barh(list(data.keys()), list(data.values()),
                           color=self.chart_colors[:len(data)],
                           alpha=0.8, edgecolor='white', linewidth=2)
            
            # Add value labels
            for i, bar in enumerate(bars):
                width = bar.get_width()
                plt.text(width + 0.1, bar.get_y() + bar.get_height()/2.,
                        f'{int(width)}', ha='left', va='center', 
                        fontweight='bold', fontsize=10)
        
        # Modern title styling with larger font
        plt.title(title, fontsize=20, fontweight='bold', 
                 color='#374151', pad=25)  # Softer gray color
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        plt.close()
        
        return save_path
    
    def create_powerpoint_report(self, team_summary, user_metrics, trend_data, date_range, selected_users=None):
        """Create a PowerPoint report"""
        prs = Presentation()
        
        # Title slide
        self._add_title_slide(prs, date_range)
        
        # Executive summary
        self._add_summary_slide(prs, team_summary)
        
        # Team performance overview
        self._add_team_overview_slide(prs, team_summary)
        
        # Individual user performance
        if selected_users:
            for user in selected_users:
                if user in user_metrics:
                    self._add_user_performance_slide(prs, user, user_metrics[user])
        else:
            # Add top 5 performers
            sorted_users = sorted(user_metrics.items(), key=lambda x: x[1]['assigned_tickets'], reverse=True)
            for user, metrics in sorted_users[:5]:
                self._add_user_performance_slide(prs, user, metrics)
        
        # Trends and insights
        self._add_trends_slide(prs, trend_data)
        
        # Save the presentation
        filename = f"jira_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        filepath = os.path.join(self.output_dir, filename)
        prs.save(filepath)
        
        return filepath
    
    def _add_title_slide(self, prs, date_range):
        """Add modern title slide with gradient-like styling"""
        slide_layout = prs.slide_layouts[0]  # Title slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        # Set modern background color
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.colors['light']
        
        # Add modern header strip
        header_strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(10), Inches(1.2)
        )
        header_strip.fill.solid()
        header_strip.fill.fore_color.rgb = self.colors['primary']
        header_strip.line.color.rgb = self.colors['primary']
        
        # Title styling with larger fonts
        title = slide.shapes.title
        title.text = "📊 JIRA DevOps Performance Dashboard"
        title_frame = title.text_frame
        title_frame.margin_top = Inches(0.3)
        title_para = title_frame.paragraphs[0]
        title_para.alignment = PP_ALIGN.CENTER
        title_run = title_para.runs[0]
        title_run.font.color.rgb = self.colors['white']
        title_run.font.size = Pt(56)  # Increased from 48
        title_run.font.bold = True
        title_run.font.name = 'Segoe UI'
        
        # Subtitle with increased font size
        subtitle = slide.placeholders[1]
        subtitle.text = f"📅 Analytics Period: {date_range['start'].strftime('%B %d, %Y')} - {date_range['end'].strftime('%B %d, %Y')}"
        subtitle_frame = subtitle.text_frame
        subtitle_frame.margin_top = Inches(0.2)
        subtitle_para = subtitle_frame.paragraphs[0]
        subtitle_para.alignment = PP_ALIGN.CENTER
        subtitle_run = subtitle_para.runs[0]
        subtitle_run.font.color.rgb = self.colors['gray']
        subtitle_run.font.size = Pt(28)  # Increased from 24
        subtitle_run.font.name = 'Segoe UI'
        
        # Add modern accent elements
        accent_box1 = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(1), Inches(5.5), Inches(3.5), Inches(1.5)
        )
        accent_box1.fill.solid()
        accent_box1.fill.fore_color.rgb = self.colors['accent']
        accent_box1.line.color.rgb = self.colors['accent']
        
        accent_text1 = accent_box1.text_frame
        accent_text1.text = "🚀 Real-time Analytics\n✨ Performance Insights"
        para1 = accent_text1.paragraphs[0]
        para1.alignment = PP_ALIGN.CENTER
        run1 = para1.runs[0]
        run1.font.color.rgb = self.colors['white']
        run1.font.size = Pt(20)  # Increased from 16
        run1.font.bold = True
        run1.font.name = 'Segoe UI'
        
        accent_box2 = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(5.5), Inches(5.5), Inches(3.5), Inches(1.5)
        )
        accent_box2.fill.solid()
        accent_box2.fill.fore_color.rgb = self.colors['secondary']
        accent_box2.line.color.rgb = self.colors['secondary']
        
        accent_text2 = accent_box2.text_frame
        accent_text2.text = "📈 Team Metrics\n🎯 Goal Tracking"
        para2 = accent_text2.paragraphs[0]
        para2.alignment = PP_ALIGN.CENTER
        run2 = para2.runs[0]
        run2.font.color.rgb = self.colors['white']
        run2.font.size = Pt(20)  # Increased from 16
        run2.font.bold = True
        run2.font.name = 'Segoe UI'
    
    def _add_summary_slide(self, prs, team_summary):
        """Add executive summary slide with improved layout and visual arrangement"""
        slide_layout = prs.slide_layouts[6]  # Blank layout for custom design
        slide = prs.slides.add_slide(slide_layout)
        
        # Set modern background
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.colors['light']
        
        # Title with better positioning
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(9), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = "📈 Executive Summary"
        title_para = title_frame.paragraphs[0]
        title_para.alignment = PP_ALIGN.CENTER
        title_run = title_para.runs[0]
        title_run.font.size = Pt(36)
        title_run.font.bold = True
        title_run.font.color.rgb = self.colors['dark']
        title_run.font.name = 'Segoe UI'
        
        # Create a two-column layout with chart on left and metrics on right
        
        # Left side: Status distribution pie chart
        if team_summary.get('status_distribution'):
            chart_path = os.path.join(self.output_dir, 'status_chart.png')
            self._create_chart('pie', team_summary['status_distribution'], 
                             '🎯 Ticket Status Distribution', chart_path)
            
            # Add chart to left side with better positioning
            slide.shapes.add_picture(chart_path, Inches(0.5), Inches(1.2), 
                                   width=Inches(4.5), height=Inches(3.5))
        
        # Right side: Metric cards in a 2x2 grid layout
        metrics_data = [
            ('📊 Total Tickets', team_summary['total_tickets'], self.colors['primary']),
            ('✅ Resolved', team_summary['resolved_tickets'], self.colors['success']),
            ('🔄 Open', team_summary['open_tickets'], self.colors['warning']),
            ('👥 Active Team', team_summary.get('active_assignees', 0), self.colors['accent'])
        ]
        
        # 2x2 grid layout for better space utilization
        card_width = 2.0
        card_height = 1.0
        start_x = 5.5
        start_y = 1.4
        col_spacing = 2.2
        row_spacing = 1.3
        
        for i, (label, value, color) in enumerate(metrics_data):
            # Calculate position in 2x2 grid
            col = i % 2
            row = i // 2
            x_pos = start_x + col * col_spacing
            y_pos = start_y + row * row_spacing
            
            # Create metric card
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_pos), Inches(y_pos), 
                Inches(card_width), Inches(card_height)
            )
            card.fill.solid()
            card.fill.fore_color.rgb = color
            card.line.width = Pt(1)
            card.line.color.rgb = self.colors['white']
            
            # Card content
            text_frame = card.text_frame
            text_frame.margin_left = Inches(0.1)
            text_frame.margin_top = Inches(0.1)
            text_frame.margin_right = Inches(0.1)
            text_frame.margin_bottom = Inches(0.1)
            
            # Label
            para1 = text_frame.paragraphs[0]
            para1.text = label
            para1.alignment = PP_ALIGN.CENTER
            run1 = para1.runs[0]
            run1.font.color.rgb = self.colors['white']
            run1.font.size = Pt(14)
            run1.font.bold = True
            run1.font.name = 'Segoe UI'
            
            # Value
            para2 = text_frame.add_paragraph()
            para2.text = str(value)
            para2.alignment = PP_ALIGN.CENTER
            run2 = para2.runs[0]
            run2.font.color.rgb = self.colors['white']
            run2.font.size = Pt(24)
            run2.font.bold = True
            run2.font.name = 'Segoe UI'
        
        # Bottom section: Resolution rate progress bar
        resolution_rate = team_summary.get('resolution_rate', 0)
        
        # Create a wide progress bar at the bottom
        progress_container = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(1), Inches(5.2), Inches(8), Inches(0.8)
        )
        progress_container.fill.solid()
        progress_container.fill.fore_color.rgb = RGBColor(230, 230, 230)
        progress_container.line.color.rgb = self.colors['gray']
        
        # Progress bar fill based on resolution rate
        if resolution_rate > 0:
            progress_width = 8 * (resolution_rate / 100)
            progress_fill = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(1), Inches(5.2), Inches(progress_width), Inches(0.8)
            )
            progress_fill.fill.solid()
            if resolution_rate >= 80:
                progress_fill.fill.fore_color.rgb = self.colors['success']
            elif resolution_rate >= 60:
                progress_fill.fill.fore_color.rgb = self.colors['warning']
            else:
                progress_fill.fill.fore_color.rgb = self.colors['danger']
            progress_fill.line.color.rgb = self.colors['white']
        
        # Progress bar text
        progress_text = slide.shapes.add_textbox(Inches(1), Inches(5.3), Inches(8), Inches(0.6))
        progress_frame = progress_text.text_frame
        progress_frame.text = f"🎯 Team Resolution Rate: {resolution_rate}%"
        progress_para = progress_frame.paragraphs[0]
        progress_para.alignment = PP_ALIGN.CENTER
        progress_run = progress_para.runs[0]
        progress_run.font.color.rgb = self.colors['dark']
        progress_run.font.size = Pt(18)
        progress_run.font.bold = True
        progress_run.font.name = 'Segoe UI'
    
    def _add_team_overview_slide(self, prs, team_summary):
        """Add team overview slide with enhanced visuals"""
        slide_layout = prs.slide_layouts[6]  # Blank layout for custom design
        slide = prs.slides.add_slide(slide_layout)
        
        # Set background
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(248, 249, 250)
        
        # Title with icon
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = "👥 Team Performance Overview"
        title_para = title_frame.paragraphs[0]
        title_para.alignment = PP_ALIGN.CENTER
        title_run = title_para.runs[0]
        title_run.font.size = Pt(36)
        title_run.font.bold = True
        title_run.font.color.rgb = self.colors['dark']
        
        # Create team metrics bar chart if data available
        if team_summary.get('status_distribution'):
            chart_path = os.path.join(self.output_dir, 'team_metrics.png')
            # Create horizontal bar chart for better space utilization
            self._create_chart('horizontal_bar', team_summary['status_distribution'],
                             '📊 Team Workload Distribution', chart_path)
            
            # Add chart
            slide.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5),
                                   width=Inches(6), height=Inches(3.5))
        
        # Team metrics cards
        metrics_data = [
            ('👨‍💻 Team Size', f"{team_summary.get('active_assignees', 'N/A')} developers", self.colors['primary']),
            ('⏰ Oldest Ticket', f"{team_summary.get('oldest_open_ticket_days', 'N/A')} days", self.colors['warning']),
            ('⚡ Avg Resolution', f"{team_summary.get('avg_resolution_time_days', 'N/A')} days", self.colors['secondary'])
        ]
        
        x_start = 7
        for i, (label, value, color) in enumerate(metrics_data):
            # Create metric card
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_start), Inches(1.5 + i * 1.2), Inches(2.5), Inches(1)
            )
            card.fill.solid()
            card.fill.fore_color.rgb = color
            card.line.color.rgb = self.colors['dark']
            card.line.width = Pt(2)
            
            # Add text to card
            text_frame = card.text_frame
            text_frame.margin_left = Inches(0.1)
            text_frame.margin_top = Inches(0.15)
            
            # Label
            para1 = text_frame.paragraphs[0]
            para1.text = label
            para1.alignment = PP_ALIGN.CENTER
            run1 = para1.runs[0]
            run1.font.color.rgb = self.colors['white']
            run1.font.size = Pt(12)
            run1.font.bold = True
            
            # Value
            para2 = text_frame.add_paragraph()
            para2.text = str(value)
            para2.alignment = PP_ALIGN.CENTER
            run2 = para2.runs[0]
            run2.font.color.rgb = self.colors['white']
            run2.font.size = Pt(16)
            run2.font.bold = True
    
    def _add_user_performance_slide(self, prs, username, user_metrics):
        """Add individual user performance slide with enhanced visuals"""
        slide_layout = prs.slide_layouts[6]  # Blank layout for custom design
        slide = prs.slides.add_slide(slide_layout)
        
        # Set background
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(248, 249, 250)
        
        # Title with user icon
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = f"👤 {username} - Performance Analysis"
        title_para = title_frame.paragraphs[0]
        title_para.alignment = PP_ALIGN.CENTER
        title_run = title_para.runs[0]
        title_run.font.size = Pt(32)
        title_run.font.bold = True
        title_run.font.color.rgb = self.colors['dark']
        
        # User performance metrics in colorful cards
        metrics_data = [
            ('📋 Assigned', user_metrics.get('assigned_tickets', 0), self.colors['primary']),
            ('✅ Resolved', user_metrics.get('resolved_tickets', 0), self.colors['success']),
            ('🔄 Open', user_metrics.get('open_tickets', 0), self.colors['warning']),
            ('⏰ Avg Resolution', f"{user_metrics.get('avg_resolution_days', 0)} days", self.colors['secondary'])
        ]
        
        # Create 2x2 grid of metric cards
        positions = [
            (Inches(1), Inches(1.8)),    # Top left
            (Inches(5.5), Inches(1.8)),  # Top right
            (Inches(1), Inches(3.2)),    # Bottom left
            (Inches(5.5), Inches(3.2))   # Bottom right
        ]
        
        for i, ((x, y), (label, value, color)) in enumerate(zip(positions, metrics_data)):
            # Create metric card
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                x, y, Inches(3.5), Inches(1.2)
            )
            card.fill.solid()
            card.fill.fore_color.rgb = color
            card.line.color.rgb = self.colors['dark']
            card.line.width = Pt(2)
            
            # Add text to card
            text_frame = card.text_frame
            text_frame.margin_left = Inches(0.2)
            text_frame.margin_top = Inches(0.2)
            
            # Label
            para1 = text_frame.paragraphs[0]
            para1.text = label
            para1.alignment = PP_ALIGN.CENTER
            run1 = para1.runs[0]
            run1.font.color.rgb = self.colors['white']
            run1.font.size = Pt(14)
            run1.font.bold = True
            
            # Value
            para2 = text_frame.add_paragraph()
            para2.text = str(value)
            para2.alignment = PP_ALIGN.CENTER
            run2 = para2.runs[0]
            run2.font.color.rgb = self.colors['white']
            run2.font.size = Pt(24)
            run2.font.bold = True
        
        # Performance indicator
        resolution_rate = user_metrics.get('resolution_rate', 0)
        
        # Performance indicator box
        perf_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(2.5), Inches(4.8), Inches(5), Inches(1)
        )
        
        perf_box.fill.solid()
        if resolution_rate >= 80:
            perf_box.fill.fore_color.rgb = self.colors['success']
            perf_icon = "🌟"
            perf_text = "Excellent Performance"
        elif resolution_rate >= 60:
            perf_box.fill.fore_color.rgb = self.colors['warning']
            perf_icon = "📈"
            perf_text = "Good Performance"
        else:
            perf_box.fill.fore_color.rgb = self.colors['danger']
            perf_icon = "💪"
            perf_text = "Room for Improvement"
        
        perf_box.line.color.rgb = self.colors['dark']
        
        # Add performance text
        perf_text_frame = perf_box.text_frame
        perf_text_frame.margin_left = Inches(0.2)
        perf_text_frame.margin_top = Inches(0.2)
        
        perf_para1 = perf_text_frame.paragraphs[0]
        perf_para1.text = f"{perf_icon} {perf_text}"
        perf_para1.alignment = PP_ALIGN.CENTER
        perf_run1 = perf_para1.runs[0]
        perf_run1.font.color.rgb = self.colors['white']
        perf_run1.font.size = Pt(16)
        perf_run1.font.bold = True
        
        perf_para2 = perf_text_frame.add_paragraph()
        perf_para2.text = f"Resolution Rate: {resolution_rate:.1f}%"
        perf_para2.alignment = PP_ALIGN.CENTER
        perf_run2 = perf_para2.runs[0]
        perf_run2.font.color.rgb = self.colors['white']
        perf_run2.font.size = Pt(14)
        perf_run2.font.bold = True
    
    def _add_trends_slide(self, prs, trend_data):
        """Add trends and insights slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Trends & Insights"
        
        content = slide.placeholders[1]
        tf = content.text_frame
        tf.clear()
        
        p = tf.paragraphs[0]
        p.text = "Weekly Ticket Creation Trends:"
        
        # Add trend data if available
        if trend_data:
            for week, data in trend_data.items():
                p = tf.add_paragraph()
                p.text = f"• {week}: {data.get('tickets_created', 0)} tickets created"
    
    def _create_priority_chart(self, priority_data):
        """Create priority distribution chart"""
        if not priority_data:
            return
        
        plt.figure(figsize=(8, 6))
        plt.pie(priority_data.values(), labels=priority_data.keys(), autopct='%1.1f%%')
        plt.title('Ticket Distribution by Priority')
        
        chart_path = os.path.join(self.output_dir, 'priority_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def _create_status_chart(self, status_data):
        """Create status distribution chart"""
        if not status_data:
            return
        
        plt.figure(figsize=(10, 6))
        plt.bar(status_data.keys(), status_data.values())
        plt.title('Ticket Distribution by Status')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        chart_path = os.path.join(self.output_dir, 'status_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def create_pdf_report(self, team_summary, user_metrics, trend_data, date_range, selected_users=None):
        """Create a modern JIRA-like PDF report"""
        filename = f"jira_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4, topMargin=0.5*72, bottomMargin=0.5*72,
                              leftMargin=0.5*72, rightMargin=0.5*72)
        styles = getSampleStyleSheet()
        story = []
        
        # JIRA-like modern colors
        jira_blue = colors.Color(0.20, 0.45, 0.95)  # JIRA blue
        jira_light_blue = colors.Color(0.95, 0.97, 1.0)  # Light blue background
        jira_dark = colors.Color(0.25, 0.31, 0.36)  # Dark text
        success_green = colors.Color(0.22, 0.69, 0.37)  # Success green
        warning_orange = colors.Color(0.95, 0.62, 0.12)  # Warning orange
        
        # Modern header style
        header_style = ParagraphStyle(
            'JiraHeader',
            parent=styles['Heading1'],
            fontSize=28,
            spaceAfter=0,  # No space since we control with table
            spaceBefore=0,
            fontName='Helvetica-Bold',
            alignment=1  # Center alignment
        )
        
        # Subheader style
        subheader_style = ParagraphStyle(
            'JiraSubHeader',
            parent=styles['Heading2'],
            fontSize=18,
            spaceAfter=15,
            spaceBefore=20,
            textColor=jira_blue,
            fontName='Helvetica-Bold'
        )
        
        # Body text style
        body_style = ParagraphStyle(
            'BodyText',
            parent=styles['Normal'],
            fontSize=12,
            textColor=jira_dark,
            spaceAfter=8,
            fontName='Helvetica'
        )
        
        # Header section with JIRA branding
        header_data = [
            [Paragraph("JIRA DEVOPS PERFORMANCE DASHBOARD", header_style)]
        ]
        header_table = Table(header_data, colWidths=[480])  # Adjusted for page width
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), jira_blue),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),  # Ensure white text
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 28),
            ('PADDING', (0, 0), (-1, -1), 30),  # Increased padding
            ('LEFTPADDING', (0, 0), (-1, -1), 20),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
            ('TOPPADDING', (0, 0), (-1, -1), 30),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 30),
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 30))
        
        # Date range section
        try:
            if isinstance(date_range, dict) and 'start' in date_range and 'end' in date_range:
                date_text = f"Report Period: {date_range['start'].strftime('%B %d, %Y')} - {date_range['end'].strftime('%B %d, %Y')}"
            else:
                date_text = "Report Period: Current Analysis"
        except Exception:
            date_text = "Report Period: Current Analysis"
            
        date_para = Paragraph(date_text, ParagraphStyle(
            'DateStyle',
            parent=styles['Normal'],
            fontSize=14,
            alignment=1,
            textColor=jira_dark,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        ))
        story.append(date_para)
        
        # Executive Summary
        story.append(Paragraph("EXECUTIVE SUMMARY", subheader_style))
        
        summary_data = [
            ['METRIC', 'VALUE', 'INDICATOR'],
            ['Total Tickets', str(team_summary.get('total_tickets', 0)), 'TARGET'],
            ['Resolved Tickets', f"{team_summary.get('resolved_tickets', 0)} ({team_summary.get('resolution_rate', 0):.1f}%)", 'COMPLETE'],
            ['Open Tickets', str(team_summary.get('open_tickets', 0)), 'ACTIVE'],
            ['Avg Resolution Time', f"{team_summary.get('avg_resolution_days', 0)} days", 'PERFORMANCE'],
            ['Active Team Members', str(team_summary.get('active_assignees', 0)), 'RESOURCES']
        ]
        
        summary_table = Table(summary_data, colWidths=[160, 160, 160])  # Total 480 points
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), jira_blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('PADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (0, 1), (-1, -1), jira_light_blue),
            ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.7, 0.7, 0.7)),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
                
        # Status Distribution
        if team_summary.get('status_distribution'):
            story.append(Paragraph("STATUS DISTRIBUTION", subheader_style))
            
            status_data = [['STATUS', 'COUNT', 'PERCENTAGE']]
            total_status = sum(team_summary['status_distribution'].values())
            
            for status, count in team_summary['status_distribution'].items():
                percentage = (count / total_status * 100) if total_status > 0 else 0
                status_data.append([status, str(count), f"{percentage:.1f}%"])
            
            status_table = Table(status_data, colWidths=[200, 140, 140])  # Total 480 points
            status_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), success_green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('FONTSIZE', (0, 1), (-1, -1), 12),
                ('PADDING', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, 1), (-1, -1), jira_light_blue),
                ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.7, 0.7, 0.7)),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(status_table)
            story.append(Spacer(1, 30))
        
        # Priority Distribution
        if team_summary.get('priority_distribution'):
            story.append(Paragraph("PRIORITY DISTRIBUTION", subheader_style))
            
            priority_data = [['PRIORITY', 'COUNT', 'PERCENTAGE']]
            total_priority = sum(team_summary['priority_distribution'].values())
            
            for priority, count in team_summary['priority_distribution'].items():
                percentage = (count / total_priority * 100) if total_priority > 0 else 0
                priority_data.append([priority, str(count), f"{percentage:.1f}%"])
            
            priority_table = Table(priority_data, colWidths=[200, 140, 140])  # Total 480 points
            priority_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), warning_orange),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('FONTSIZE', (0, 1), (-1, -1), 12),
                ('PADDING', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, 1), (-1, -1), jira_light_blue),
                ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.7, 0.7, 0.7)),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(priority_table)
            story.append(Spacer(1, 30))
        
        # Individual Performance Section
        if user_metrics:
            story.append(Paragraph("INDIVIDUAL PERFORMANCE", subheader_style))
            
            users_to_include = selected_users if selected_users else list(user_metrics.keys())[:5]
            
            for username in users_to_include:
                if username in user_metrics:
                    metrics = user_metrics[username]
                    
                    # Performance indicator
                    resolution_rate = metrics.get('resolution_rate', 0)
                    if resolution_rate >= 80:
                        performance_icon = "EXCELLENT"
                        perf_color = success_green
                    elif resolution_rate >= 60:
                        performance_icon = "GOOD"
                        perf_color = warning_orange
                    else:
                        performance_icon = "IMPROVING"
                        perf_color = colors.Color(0.85, 0.35, 0.35)
                    
                    # User performance table
                    user_data = [
                        ['METRIC', 'VALUE', 'STATUS'],
                        ['Assigned Tickets', str(metrics.get('assigned_tickets', 0)), 'TOTAL'],
                        ['Resolved Tickets', f"{metrics.get('resolved_tickets', 0)} ({metrics.get('resolution_rate', 0):.1f}%)", 'COMPLETE'],
                        ['Open Tickets', str(metrics.get('open_tickets', 0)), 'ACTIVE'],
                        ['Avg Resolution Time', f"{metrics.get('avg_resolution_days', 0)} days", 'SPEED']
                    ]
                    
                    # Add user header
                    user_header = Paragraph(f"{username} - {performance_icon}", ParagraphStyle(
                        'UserHeader',
                        parent=styles['Heading3'],
                        fontSize=16,
                        textColor=perf_color,
                        fontName='Helvetica-Bold',
                        spaceAfter=10
                    ))
                    story.append(user_header)
                    
                    user_table = Table(user_data, colWidths=[160, 160, 160])  # Total 480 points
                    user_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), perf_color),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 13),
                        ('FONTSIZE', (0, 1), (-1, -1), 11),
                        ('PADDING', (0, 0), (-1, -1), 8),
                        ('BACKGROUND', (0, 1), (-1, -1), jira_light_blue),
                        ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.7, 0.7, 0.7)),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ]))
                    
                    story.append(user_table)
                    story.append(Spacer(1, 20))
        
        # Footer
        footer_data = [['Generated with JIRA Advanced Analytics - Modern Dashboard Report']]
        footer_table = Table(footer_data, colWidths=[480])  # Adjusted for page width
        footer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.Color(0.55, 0.58, 0.96)),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 15),
        ]))
        
        story.append(Spacer(1, 30))
        story.append(footer_table)
        
        # Build PDF
        doc.build(story)
        return filepath
    
    def cleanup_temp_files(self):
        """Clean up temporary chart files"""
        temp_files = ['priority_chart.png', 'status_chart.png']
        for file in temp_files:
            filepath = os.path.join(self.output_dir, file)
            if os.path.exists(filepath):
                os.remove(filepath)
