from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import copy

doc = Document()

# ============ 页面设置 ============
sections = doc.sections
for section in sections:
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

# ============ 样式定义 ============
THEME_COLOR = RGBColor(0x1A, 0x5C, 0x8E)  # 深蓝科技色
DARK_TEXT = RGBColor(0x2D, 0x2D, 0x2D)
GRAY_TEXT = RGBColor(0x5A, 0x5A, 0x5A)

def set_font(run, name_cn='微软雅黑', name_en='Segoe UI', size=10.5, bold=False, color=DARK_TEXT):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name_en
    r = run._element
    r.rPr.rFonts.set(qn('w:eastAsia'), name_cn)

def add_heading_styled(text, level=1):
    p = doc.add_paragraph()
    p.space_before = Pt(16)
    p.space_after = Pt(6)
    run = p.add_run(text)
    if level == 1:
        set_font(run, size=14, bold=True, color=THEME_COLOR)
    else:
        set_font(run, size=11, bold=True, color=DARK_TEXT)
    # 添加下划线装饰
    pPr = p._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="6" w:space="4" w:color="{THEME_COLOR}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)
    return p

def add_bullet(text, indent=0.5):
    p = doc.add_paragraph()
    p.space_before = Pt(2)
    p.space_after = Pt(2)
    pf = p.paragraph_format
    pf.left_indent = Cm(indent)
    pf.first_line_indent = Cm(-0.4)
    run = p.add_run('▸ ' + text)
    set_font(run, size=10, color=DARK_TEXT)
    return p

def add_normal(text, indent=0, space_before=2, space_after=2):
    p = doc.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    run = p.add_run(text)
    set_font(run, size=10, color=DARK_TEXT)
    return p

def add_job_header(period, company, title):
    p = doc.add_paragraph()
    p.space_before = Pt(10)
    p.space_after = Pt(4)
    run1 = p.add_run(period + '    ')
    set_font(run1, size=10, bold=False, color=GRAY_TEXT)
    run2 = p.add_run(company + '    ')
    set_font(run2, size=10.5, bold=True, color=THEME_COLOR)
    run3 = p.add_run(title)
    set_font(run3, size=10, bold=True, color=DARK_TEXT)
    return p

def add_project_header(name):
    p = doc.add_paragraph()
    p.space_before = Pt(10)
    p.space_after = Pt(3)
    run = p.add_run(name)
    set_font(run, size=10.5, bold=True, color=DARK_TEXT)
    return p

# ============ 头部信息 ============
# 姓名
p = doc.add_paragraph()
p.space_after = Pt(4)
run = p.add_run('周 楠')
set_font(run, size=22, bold=True, color=THEME_COLOR)

# 职位
p = doc.add_paragraph()
p.space_before = Pt(0)
p.space_after = Pt(4)
run = p.add_run('前端架构师 / 全栈工程师')
set_font(run, size=12, bold=False, color=GRAY_TEXT)

# 联系方式 - 一行展示
p = doc.add_paragraph()
p.space_before = Pt(4)
p.space_after = Pt(4)
contact_info = '📱 13750510217  |  📧 815862476@qq.com  |  📍 内蒙古乌兰察布市  |  10年+经验'
run = p.add_run(contact_info)
set_font(run, size=9.5, color=GRAY_TEXT)

# ============ 个人简介 ============
add_heading_styled('个人简介')
summary = (
    '10年 Web 前端开发经验，具备从零搭建前端架构到团队管理的全链路能力。'
    '曾就职于 IBM、德勤等企业，主导多个大型项目的前端架构设计与微前端落地。'
    '精通 Vue/React 生态，具备 Flutter 跨端开发经验。'
    '近期深入研究 AI 工程化方向，熟悉 LangChain、AI Agent 架构设计，'
    '具备将 AI 能力融入前端产品的实践经验，致力于探索 AI + 前端的创新应用场景。'
)
add_normal(summary, space_before=4, space_after=8)

# ============ 核心技能 ============
add_heading_styled('核心技能')
skills = [
    '前端框架：精通 Vue2/Vue3、React，熟练使用 Umi、Next.js 等上层框架，具备大量企业级项目实战经验',
    '架构能力：微前端架构设计与落地（Qiankun），公共组件库封装，前端工程化体系搭建',
    '跨端开发：熟练使用 Flutter + Dart 开发 iOS/Android 应用，多个项目成功上线',
    'UI 体系：深度使用 Ant Design、Element UI、AG-Grid 等组件库，具备复杂表格/表单场景解决方案',
    'AI 工程化：熟悉 Python、FastAPI 后端开发，掌握 LangChain 框架及 AI Agent 开发范式，'
    '了解 RAG、Prompt Engineering、Tool Calling 等核心概念，并在日常工作中应用 AI 辅助提效',
    '工程工具：Less/Sass/Stylus、Webpack/Vite、Git、CI/CD，熟悉 GitLab、Jira、Confluence 协作流程',
    '团队管理：前端团队 Leader 经验，负责技术选型、任务分配、Code Review、培训面试及跨部门协调',
]
for s in skills:
    add_bullet(s)

# ============ 工作经历 ============
add_heading_styled('工作经历')

# IBM
add_job_header('2022.11 – 至今', 'IBM', '前端架构师')
add_bullet('主导项目前端架构搭建，设计并落地基于 Qiankun 的微前端方案，支持多团队异构技术栈并行开发', 0.8)
add_bullet('负责公共组件库封装与维护，建立前端开发规范，推动代码质量体系化（Code Review + 技术分享）', 0.8)
add_bullet('统筹前端团队任务进度管理、开发资源协调、新人培训及面试工作', 0.8)
add_bullet('引入 AG-Grid 解决复杂表格场景，自定义高级表头与配置化表格方案', 0.8)
p = add_normal('技术栈：Vue2/Vue3、React、Qiankun、AG-Grid、Ant Design、Element UI', 0.8)

# 德勤
add_job_header('2019.06 – 2022.11', '德勤 Deloitte', '前端架构师')
add_bullet('负责多条业务线前端架构设计，公共组件封装，建立可复用的前端基础设施', 0.8)
add_bullet('推动德勤内部首个 Flutter 项目落地，完成 iOS/Android 双端应用交付，获得客户高度认可', 0.8)
add_bullet('与业务方对接需求，使用 Axure 产出原型及需求文档，提升需求-开发流转效率', 0.8)
add_bullet('团队管理：任务进度管控、培训体系搭建、面试及资源协调', 0.8)
p = add_normal('技术栈：Vue2、Flutter、React、Element UI、Ant Design', 0.8)

# 美的
add_job_header('2017.05 – 2019.06', '美的集团', '前端工程师')
add_bullet('负责 Web 端与 Hybrid APP 端开发，针对多设备适配形成标准化解决方案', 0.8)
add_bullet('与后端团队紧密协作，完成接口联调、多环境部署切换及上线工作', 0.8)
p = add_normal('技术栈：Vue2、Angular、Element UI', 0.8)

# 泰一
add_job_header('2015.11 – 2017.03', '广东泰一高新技术发展有限公司', '前端工程师')
add_bullet('独立负责公司 Web 前端开发及网站运维，从零搭建 PC 端与移动端官网', 0.8)
add_bullet('协调设计团队完成品牌官网策划、开发、备案全流程', 0.8)
p = add_normal('技术栈：jQuery、Bootstrap、Vue2、Element', 0.8)

# ============ 项目经历 ============
add_heading_styled('项目经历')

# 项目1
add_project_header('一汽大众 — SUPER BOM 明细表生命周期管理')
add_normal('担任职位：前端架构师', 0.5)
add_bullet('主导项目前端架构搭建与公共组件封装；针对海量数据表格场景，引入 AG-Grid 替代 Ant Design Table，'
           '自定义开发高级表头、列配置、虚拟滚动等功能，显著提升大数据量渲染性能', 0.8)
add_bullet('日常管控前端任务分配及进度，定期组织代码 Review 和技术分享', 0.8)
add_normal('技术栈：Vue2/Vue3、Ant Design、AG-Grid、Qiankun', 0.5)

# 项目2
add_project_header('一汽大众 — EPIC 产品/装备全生命周期管理')
add_normal('担任职位：前端架构师', 0.5)
add_bullet('引入 Qiankun 搭建微前端基座，实现多团队、多技术栈模块独立开发与集成部署', 0.8)
add_bullet('负责公共组件封装及前端页面开发，定期组织代码 Review 与技术分享', 0.8)
add_normal('技术栈：React、Umi、Ant Design、AG-Grid', 0.5)

# 项目3
add_project_header('西门子 — Siemore APP（Flutter 跨端）')
add_normal('担任职位：前端架构师', 0.5)
add_bullet('使用 Flutter 开发 iOS & Android 双端应用，涵盖 Mobile Working、Carteen、Smart Parking 等十余个模块', 0.8)
add_bullet('负责项目管理及 Flutter 技术培训，推动团队跨端开发能力建设', 0.8)
add_bullet('独立完成需求调研，使用 Axure 输出原型供设计评审，获得客户表扬信', 0.8)
add_normal('技术栈：Flutter、Dart、Vue2、Element', 0.5)

# 项目4
add_project_header('西门子 — "比武论道" APP（Flutter 跨端）')
add_normal('担任职位：前端架构师', 0.5)
add_bullet('基于 Flutter 开发企业内部学习平台 APP，支持文档浏览、在线考试、积分等级等功能', 0.8)
add_bullet('同步使用 Vue + Element 搭建管理后台，支撑内容发布与会员管理', 0.8)
add_normal('技术栈：Flutter、Dart、Vue2、Element', 0.5)

# 项目5
add_project_header('长城汽车 — 欧拉欧洲官网')
add_normal('担任职位：前端架构师 / 前端 Leader', 0.5)
add_bullet('负责项目框架搭建及公共组件封装，带领 5 人前端团队按期交付', 0.8)
add_bullet('项目面临页面量大、UI 还原度要求高、工期紧等挑战，通过合理任务拆解与进度管控顺利上线', 0.8)
add_normal('技术栈：Vue2、Element', 0.5)

# 项目6
add_project_header('长安汽车 — 移动 APP 项目')
add_normal('担任职位：技术经理', 0.5)
add_bullet('担任项目技术经理，主导原型设计、资源调配，对原有内部 APP 进行迁移与定制化开发', 0.8)
add_normal('技术栈：Vue2、Vuex、Axios', 0.5)

# ============ 教育背景 ============
add_heading_styled('教育背景')
p = doc.add_paragraph()
p.space_before = Pt(4)
p.space_after = Pt(4)
run1 = p.add_run('广东嘉应学院')
set_font(run1, size=10.5, bold=True, color=DARK_TEXT)
run2 = p.add_run('    计算机科学与技术（本科）')
set_font(run2, size=10, color=GRAY_TEXT)

# ============ 保存 ============
output_path = '/Users/soya/Desktop/AI/langchain-learning/周楠_前端架构师_简历.docx'
doc.save(output_path)
print(f'简历已生成: {output_path}')
