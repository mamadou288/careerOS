from django.urls import path
from files.views import (
    FileAttachmentListCreateView,
    FileAttachmentDetailView,
    FileAttachmentDownloadView,
    BulkFileAttachmentCreateView,
    FileAttachmentVersionCreateView
)

app_name = 'files'

urlpatterns = [
    # File attachment endpoints
    path('file-attachments/', FileAttachmentListCreateView.as_view(), name='file-attachment-list-create'),
    path('file-attachments/bulk/', BulkFileAttachmentCreateView.as_view(), name='file-attachment-bulk-create'),
    path('file-attachments/<uuid:id>/', FileAttachmentDetailView.as_view(), name='file-attachment-detail'),
    path('file-attachments/<uuid:id>/download/',
         FileAttachmentDownloadView.as_view(), name='file-attachment-download'),
    path('file-attachments/<uuid:attachment_id>/versions/',
         FileAttachmentVersionCreateView.as_view(), name='file-attachment-version-create'),
]
