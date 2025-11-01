# 设置界面

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QVBoxLayout, QWidget,
                            QFormLayout, QMessageBox)
from PyQt6.QtGui import QFont, QIntValidator
from qfluentwidgets import (CardWidget, SubtitleLabel, CaptionLabel,
                           PrimaryPushButton, PushButton, StrongBodyLabel,
                           LineEdit, ScrollArea, FluentIcon as FIF,
                           InfoBar, InfoBarPosition, TextEdit, TimePicker)
from PyQt6.QtCore import QTime
from utils.logger import get_logger
from config import config


class OllamaConfigCard(CardWidget):
    """Ollama 配置卡片"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUI()
    
    def setupUI(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        
        # 卡片标题
        title_label = StrongBodyLabel("Ollama 本地模型配置")
        title_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignLeft)
        
        # 服务地址
        self.base_url_edit = LineEdit()
        self.base_url_edit.setPlaceholderText("http://127.0.0.1:11434")
        form_layout.addRow("服务地址:", self.base_url_edit)
        
        # 模型名称
        self.model_edit = LineEdit()
        self.model_edit.setPlaceholderText("输入模型名称，例如 llama3.1")
        form_layout.addRow("模型名称:", self.model_edit)

        # 历史轮数
        self.max_history_edit = LineEdit()
        self.max_history_edit.setPlaceholderText("保留的历史轮数，例如 6")
        self.max_history_edit.setValidator(QIntValidator(1, 50, self))
        form_layout.addRow("历史轮数:", self.max_history_edit)

        # 请求超时
        self.timeout_edit = LineEdit()
        self.timeout_edit.setPlaceholderText("请求超时时间（秒），例如 60")
        self.timeout_edit.setValidator(QIntValidator(5, 600, self))
        form_layout.addRow("请求超时:", self.timeout_edit)
        
        # 系统提示词
        self.system_prompt_edit = TextEdit()
        self.system_prompt_edit.setPlaceholderText("可选：为AI客服设置系统提示词，指导回复语气和风格")
        self.system_prompt_edit.setFixedHeight(100)
        form_layout.addRow("系统提示词:", self.system_prompt_edit)
                
        layout.addLayout(form_layout)
        
        # 说明文本
        description_label = CaptionLabel(
            "请确保本地 Ollama 服务已启动并可通过上述地址访问。\n"
            "建议选择适合客服场景的中文模型，并根据需要调整提示词与历史轮数。"
        )
        description_label.setStyleSheet("color: #666; padding: 8px 0;")
        layout.addWidget(description_label)
    
    def getConfig(self) -> dict:
        """获取配置"""
        base_url = self.base_url_edit.text().strip() or "http://127.0.0.1:11434"
        model_name = self.model_edit.text().strip()
        system_prompt = self.system_prompt_edit.toPlainText().strip()

        def _parse_int(line_edit: LineEdit, default: int) -> int:
            text = line_edit.text().strip()
            try:
                value = int(text)
                return value if value > 0 else default
            except (TypeError, ValueError):
                return default

        history = _parse_int(self.max_history_edit, 6)
        timeout = _parse_int(self.timeout_edit, 60)

        return {
            "ollama_base_url": base_url,
            "ollama_model": model_name,
            "ollama_system_prompt": system_prompt,
            "ollama_max_history": history,
            "ollama_timeout": timeout
        }
    
    def setConfig(self, config: dict):
        """设置配置"""
        self.base_url_edit.setText(config.get("ollama_base_url", "http://127.0.0.1:11434"))
        self.model_edit.setText(config.get("ollama_model", ""))
        self.system_prompt_edit.setText(config.get("ollama_system_prompt", ""))
        self.max_history_edit.setText(str(config.get("ollama_max_history", 6)))
        self.timeout_edit.setText(str(config.get("ollama_timeout", 60)))


class BusinessHoursCard(CardWidget):
    """业务时间配置卡片"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUI()
    
    def setupUI(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        
        # 卡片标题
        title_label = StrongBodyLabel("业务时间设置")
        title_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignLeft)
        
        # 开始时间
        self.start_time_picker = TimePicker()
        self.start_time_picker.setTime(QTime(8, 0))  # 默认8:00
        form_layout.addRow("开始时间:", self.start_time_picker)
        
        # 结束时间
        self.end_time_picker = TimePicker()
        self.end_time_picker.setTime(QTime(23, 0))  # 默认23:00
        form_layout.addRow("结束时间:", self.end_time_picker)
        
        layout.addLayout(form_layout)
        
        # 说明文本
        description_label = CaptionLabel(
            "设置AI客服的工作时间。在工作时间内，系统将自动响应客户消息。\n"
            "在非工作时间，系统将不会自动回复。"
        )
        description_label.setStyleSheet("color: #666; padding: 8px 0;")
        layout.addWidget(description_label)
    
    def getConfig(self) -> dict:
        """获取配置"""
        return {
            "businessHours": {
                "start": self.start_time_picker.getTime().toString("HH:mm"),
                "end": self.end_time_picker.getTime().toString("HH:mm")
            }
        }
    
    def setConfig(self, config: dict):
        """设置配置"""
        business_hours = config.get("businessHours", {})
        
        # 解析开始时间
        start_time_str = business_hours.get("start", "08:00")
        start_time = QTime.fromString(start_time_str, "HH:mm")
        if start_time.isValid():
            self.start_time_picker.setTime(start_time)
        
        # 解析结束时间
        end_time_str = business_hours.get("end", "23:00")
        end_time = QTime.fromString(end_time_str, "HH:mm")
        if end_time.isValid():
            self.end_time_picker.setTime(end_time)


class SettingUI(QFrame):
    """设置界面"""
    
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.logger = get_logger("SettingUI")
        self.setupUI()
        self.loadConfig()
        
        # 设置对象名
        self.setObjectName("设置")
    
    def setupUI(self):
        """设置主界面UI"""
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(25)
        
        # 创建头部区域
        header_widget = self.createHeaderWidget()
        
        # 创建内容区域
        content_widget = self.createContentWidget()
        
        # 连接按钮信号
        self.save_btn.clicked.connect(self.onSaveConfig)
        self.reset_btn.clicked.connect(self.onResetConfig)
        
        # 添加到主布局
        main_layout.addWidget(header_widget)
        main_layout.addWidget(content_widget, 1)
    
    def createHeaderWidget(self):
        """创建头部区域"""
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(20)
        
        # 标题
        title_label = SubtitleLabel("系统设置")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        
        # 描述
        description_label = CaptionLabel("配置AI客服的基本参数和工作时间")
        description_label.setStyleSheet("color: #666;")
        
        # 左侧标题区域
        title_area = QWidget()
        title_layout = QVBoxLayout(title_area)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(5)
        title_layout.addWidget(title_label)
        title_layout.addWidget(description_label)
        
        # 按钮区域
        buttons_widget = QWidget()
        buttons_layout = QHBoxLayout(buttons_widget)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(10)
        
        # 重置按钮
        self.reset_btn = PushButton("重置")
        self.reset_btn.setIcon(FIF.UPDATE)
        self.reset_btn.setFixedSize(80, 40)
        
        # 保存按钮
        self.save_btn = PrimaryPushButton("保存")
        self.save_btn.setIcon(FIF.SAVE)
        self.save_btn.setFixedSize(100, 40)
        
        buttons_layout.addWidget(self.reset_btn)
        buttons_layout.addWidget(self.save_btn)
        
        # 添加到头部布局
        header_layout.addWidget(title_area)
        header_layout.addStretch()
        header_layout.addWidget(buttons_widget)
        
        return header_widget
    
    def createContentWidget(self):
        """创建内容区域"""
        # 滚动区域
        scroll_area = ScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # 去除边框
        scroll_area.setStyleSheet("""
            ScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        # 内容容器
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # 创建配置卡片
        self.ollama_config_card = OllamaConfigCard()
        self.business_hours_card = BusinessHoursCard()
        
        # 添加到布局
        content_layout.addWidget(self.ollama_config_card)
        content_layout.addWidget(self.business_hours_card)
        content_layout.addStretch()
        
        # 设置容器样式
        content_container.setStyleSheet("""
            QWidget {
                background-color: transparent;
                border: none;
            }
        """)
        
        scroll_area.setWidget(content_container)
        
        return scroll_area
    
    def loadConfig(self):
        """从config模块加载配置"""
        try:            
            loaded_config = {
                "ollama_base_url": config.get("ollama_base_url", "http://127.0.0.1:11434"),
                "ollama_model": config.get("ollama_model", ""),
                "ollama_system_prompt": config.get("ollama_system_prompt", ""),
                "ollama_max_history": config.get("ollama_max_history", 6),
                "ollama_timeout": config.get("ollama_timeout", 60),
                "businessHours": config.get("businessHours", {"start": "08:00", "end": "23:00"})
            }
            
            # 验证并设置配置
            self._validateAndSetConfig(loaded_config)
            self.logger.info("配置加载成功")
            
        except Exception as e:
            self.logger.error(f"加载配置失败: {e}")
            QMessageBox.warning(self, "加载失败", f"加载配置失败：{str(e)}")
            self._loadDefaultConfig()
    
    def _loadDefaultConfig(self):
        """加载默认配置"""
        default_config = {
            "ollama_base_url": "http://127.0.0.1:11434",
            "ollama_model": "llama3.1",
            "ollama_system_prompt": "",
            "ollama_max_history": 6,
            "ollama_timeout": 60,
            "businessHours": {
                "start": "08:00",
                "end": "23:00"
            }
        }
        
        self.ollama_config_card.setConfig(default_config)
        self.business_hours_card.setConfig(default_config)
        self.logger.info("已加载默认配置")
    
    def _validateAndSetConfig(self, config_data):
        """验证并设置配置"""
        validated_config = {
            "ollama_base_url": config_data.get("ollama_base_url", "http://127.0.0.1:11434"),
            "ollama_model": config_data.get("ollama_model", "llama3.1"),
            "ollama_system_prompt": config_data.get("ollama_system_prompt", ""),
            "ollama_max_history": config_data.get("ollama_max_history", 6),
            "ollama_timeout": config_data.get("ollama_timeout", 60),
            "businessHours": config_data.get("businessHours", {"start": "08:00", "end": "23:00"})
        }
        
        # 转换数值类型
        try:
            validated_config["ollama_max_history"] = max(1, int(validated_config["ollama_max_history"]))
        except (TypeError, ValueError):
            validated_config["ollama_max_history"] = 6
        try:
            validated_config["ollama_timeout"] = max(5, int(validated_config["ollama_timeout"]))
        except (TypeError, ValueError):
            validated_config["ollama_timeout"] = 60
        
        # 验证businessHours格式
        business_hours = validated_config["businessHours"]
        if not isinstance(business_hours, dict):
            business_hours = {"start": "08:00", "end": "23:00"}
            validated_config["businessHours"] = business_hours
        
        if "start" not in business_hours:
            business_hours["start"] = "08:00"
        if "end" not in business_hours:
            business_hours["end"] = "23:00"
        
        # 设置到界面
        self.ollama_config_card.setConfig(validated_config)
        self.business_hours_card.setConfig(validated_config)
    
    def onSaveConfig(self):
        """保存配置到config模块"""
        try:
            # 获取配置
            ollama_config = self.ollama_config_card.getConfig()
            business_config = self.business_hours_card.getConfig()
            
            # 合并配置
            new_config = {**ollama_config, **business_config}
            
            # 验证必填项
            if not ollama_config.get("ollama_model"):
                QMessageBox.warning(self, "配置错误", "请输入模型名称！")
                return
            
            base_url = ollama_config.get("ollama_base_url")
            if not base_url:
                QMessageBox.warning(self, "配置错误", "请输入 Ollama 服务地址！")
                return
            
            max_history = ollama_config.get("ollama_max_history", 6)
            if not isinstance(max_history, int) or max_history <= 0:
                QMessageBox.warning(self, "配置错误", "历史轮数必须为正整数！")
                return
            
            timeout = ollama_config.get("ollama_timeout", 60)
            if not isinstance(timeout, int) or timeout <= 0:
                QMessageBox.warning(self, "配置错误", "请求超时必须为正整数！")
                return
            
            # 验证时间设置
            start_time = self.business_hours_card.start_time_picker.getTime()
            end_time = self.business_hours_card.end_time_picker.getTime()
            
            if start_time >= end_time:
                QMessageBox.warning(self, "时间设置错误", "开始时间必须早于结束时间！")
                return
            
            # 使用config模块保存配置
            config.update(new_config, save=True)
            
            self.logger.info("配置保存成功")
            
            # 显示成功消息
            InfoBar.success(
                title="保存成功",
                content="配置已保存！",
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )
            
        except Exception as e:
            self.logger.error(f"保存配置失败: {e}")
            QMessageBox.critical(self, "保存失败", f"保存配置时发生错误：{str(e)}")
    
    def onResetConfig(self):
        """重置配置"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要重置所有配置吗？\n这将重新加载配置文件中的原始设置。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # 使用config模块重新加载配置文件
                config.reload()
                self.loadConfig()
                self.logger.info("配置已重置")
                
                InfoBar.success(
                    title="重置成功",
                    content="配置已重置为配置文件中的设置！",
                    orient=Qt.Orientation.Horizontal,
                    isClosable=True,
                    position=InfoBarPosition.TOP,
                    duration=2000,
                    parent=self
                )
            except Exception as e:
                self.logger.error(f"重置配置失败: {e}")
                QMessageBox.critical(self, "重置失败", f"重置配置失败：{str(e)}")
    
 