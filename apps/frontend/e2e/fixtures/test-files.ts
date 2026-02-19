/**
 * Test File Fixtures
 *
 * Factory functions for generating unique test file data for E2E upload testing.
 * Uses timestamp-based filenames to prevent conflicts during parallel test execution.
 *
 * @see https://playwright.dev/docs/test-fixtures
 */

/**
 * Supported file types matching backend FileType enum
 */
export type FileType = 'pdf' | 'word' | 'excel' | 'powerpoint' | 'image' | 'text' | 'other';

/**
 * Test file metadata
 */
export interface TestFile {
  name: string;
  mimeType: string;
  extension: string;
  size: number;
  content: string | Buffer;
  fileType: FileType;
}

/**
 * Test file upload data for API requests
 */
export interface TestFileUpload {
  file: TestFile;
  description?: string;
  isActive?: boolean;
}

/**
 * File size constants for testing size limits
 */
export const FILE_SIZES = {
  /** 1 KB - Tiny file */
  TINY: 1024,
  /** 10 KB - Small file */
  SMALL: 10 * 1024,
  /** 100 KB - Medium file */
  MEDIUM: 100 * 1024,
  /** 1 MB - Standard file */
  STANDARD: 1024 * 1024,
  /** 5 MB - Large file */
  LARGE: 5 * 1024 * 1024,
  /** 10 MB - Near limit file */
  NEAR_LIMIT: 10 * 1024 * 1024,
} as const;

/**
 * MIME type mappings for common file types
 */
export const MIME_TYPES = {
  // PDF
  PDF: 'application/pdf',
  // Word documents
  DOC: 'application/msword',
  DOCX: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  // Excel spreadsheets
  XLS: 'application/vnd.ms-excel',
  XLSX: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  // PowerPoint presentations
  PPT: 'application/vnd.ms-powerpoint',
  PPTX: 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  // Images
  PNG: 'image/png',
  JPEG: 'image/jpeg',
  GIF: 'image/gif',
  // Text
  TXT: 'text/plain',
  // Other
  CSV: 'text/csv',
  JSON: 'application/json',
  XML: 'application/xml',
} as const;

/**
 * Forbidden file extensions that should be rejected by the backend
 */
export const FORBIDDEN_EXTENSIONS = [
  // Executables
  '.exe', '.dll', '.so', '.bin', '.bat', '.cmd', '.msi', '.sh',
  // Scripts
  '.js', '.py', '.php', '.rb', '.pl',
  // Other dangerous files
  '.app', '.jar', '.com', '.gadget', '.ws', '.wsf', '.vb', '.vbs',
  '.ps1', '.ps1xml', '.ps2', '.ps2xml', '.psc1', '.psc2',
  '.msh', '.msh1', '.msh2', '.mshxml', '.msh1xml', '.msh2xml',
] as const;

/**
 * Generates a unique filename using timestamp and random suffix.
 * Format: test-file-{timestamp}-{random}.{extension}
 *
 * @param extension - File extension (with or without leading dot)
 * @param prefix - Optional prefix for the filename (default: 'test-file')
 * @returns Unique filename string
 */
export function generateFileName(extension: string, prefix: string = 'test-file'): string {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 8);
  const ext = extension.startsWith('.') ? extension : `.${extension}`;
  return `${prefix}-${timestamp}-${random}${ext}`;
}

/**
 * Generates text content of specified size.
 * Useful for creating test files with specific sizes.
 *
 * @param sizeInBytes - Desired content size in bytes
 * @returns String content of specified size
 */
export function generateTextContent(sizeInBytes: number): string {
  const baseText = 'Test file content for E2E testing. ';
  const repetitions = Math.ceil(sizeInBytes / baseText.length);
  return baseText.repeat(repetitions).substring(0, sizeInBytes);
}

/**
 * Generates a test text file with customizable properties.
 *
 * @param overrides - Optional partial file data to override defaults
 * @returns Complete test file object
 */
export function generateTextFile(overrides?: Partial<TestFile>): TestFile {
  const defaultFile: TestFile = {
    name: generateFileName('txt'),
    mimeType: MIME_TYPES.TXT,
    extension: '.txt',
    size: FILE_SIZES.SMALL,
    content: generateTextContent(FILE_SIZES.SMALL),
    fileType: 'text',
  };

  if (overrides) {
    // If size is overridden, regenerate content to match
    const size = overrides.size ?? defaultFile.size;
    const content = overrides.content ?? generateTextContent(size);
    return {
      ...defaultFile,
      ...overrides,
      content,
    };
  }

  return defaultFile;
}

/**
 * Generates a test PDF file metadata.
 * Note: Actual PDF content would need to be generated or loaded from fixtures.
 *
 * @param overrides - Optional partial file data to override defaults
 * @returns Test file object for PDF
 */
export function generatePDFFile(overrides?: Partial<TestFile>): TestFile {
  const defaultFile: TestFile = {
    name: generateFileName('pdf'),
    mimeType: MIME_TYPES.PDF,
    extension: '.pdf',
    size: FILE_SIZES.MEDIUM,
    content: '%PDF-1.4 Test PDF content',
    fileType: 'pdf',
  };

  return {
    ...defaultFile,
    ...overrides,
  };
}

/**
 * Generates a test image file metadata.
 *
 * @param imageType - Image type: 'png', 'jpeg', or 'gif' (default: 'png')
 * @param overrides - Optional partial file data to override defaults
 * @returns Test file object for image
 */
export function generateImageFile(
  imageType: 'png' | 'jpeg' | 'gif' = 'png',
  overrides?: Partial<TestFile>
): TestFile {
  const mimeTypeMap = {
    png: MIME_TYPES.PNG,
    jpeg: MIME_TYPES.JPEG,
    gif: MIME_TYPES.GIF,
  };

  const defaultFile: TestFile = {
    name: generateFileName(imageType),
    mimeType: mimeTypeMap[imageType],
    extension: `.${imageType}`,
    size: FILE_SIZES.MEDIUM,
    content: `Fake ${imageType.toUpperCase()} image content for testing`,
    fileType: 'image',
  };

  return {
    ...defaultFile,
    ...overrides,
  };
}

/**
 * Generates a test Word document file metadata.
 *
 * @param docType - Document type: 'doc' or 'docx' (default: 'docx')
 * @param overrides - Optional partial file data to override defaults
 * @returns Test file object for Word document
 */
export function generateWordFile(
  docType: 'doc' | 'docx' = 'docx',
  overrides?: Partial<TestFile>
): TestFile {
  const mimeTypeMap = {
    doc: MIME_TYPES.DOC,
    docx: MIME_TYPES.DOCX,
  };

  const defaultFile: TestFile = {
    name: generateFileName(docType),
    mimeType: mimeTypeMap[docType],
    extension: `.${docType}`,
    size: FILE_SIZES.MEDIUM,
    content: `Fake ${docType.toUpperCase()} document content for testing`,
    fileType: 'word',
  };

  return {
    ...defaultFile,
    ...overrides,
  };
}

/**
 * Generates a test Excel spreadsheet file metadata.
 *
 * @param excelType - Excel type: 'xls' or 'xlsx' (default: 'xlsx')
 * @param overrides - Optional partial file data to override defaults
 * @returns Test file object for Excel spreadsheet
 */
export function generateExcelFile(
  excelType: 'xls' | 'xlsx' = 'xlsx',
  overrides?: Partial<TestFile>
): TestFile {
  const mimeTypeMap = {
    xls: MIME_TYPES.XLS,
    xlsx: MIME_TYPES.XLSX,
  };

  const defaultFile: TestFile = {
    name: generateFileName(excelType),
    mimeType: mimeTypeMap[excelType],
    extension: `.${excelType}`,
    size: FILE_SIZES.MEDIUM,
    content: `Fake ${excelType.toUpperCase()} spreadsheet content for testing`,
    fileType: 'excel',
  };

  return {
    ...defaultFile,
    ...overrides,
  };
}

/**
 * Generates a test PowerPoint file metadata.
 *
 * @param pptType - PowerPoint type: 'ppt' or 'pptx' (default: 'pptx')
 * @param overrides - Optional partial file data to override defaults
 * @returns Test file object for PowerPoint presentation
 */
export function generatePowerPointFile(
  pptType: 'ppt' | 'pptx' = 'pptx',
  overrides?: Partial<TestFile>
): TestFile {
  const mimeTypeMap = {
    ppt: MIME_TYPES.PPT,
    pptx: MIME_TYPES.PPTX,
  };

  const defaultFile: TestFile = {
    name: generateFileName(pptType),
    mimeType: mimeTypeMap[pptType],
    extension: `.${pptType}`,
    size: FILE_SIZES.MEDIUM,
    content: `Fake ${pptType.toUpperCase()} presentation content for testing`,
    fileType: 'powerpoint',
  };

  return {
    ...defaultFile,
    ...overrides,
  };
}

/**
 * Generates a test file upload request data.
 *
 * @param file - Test file to upload
 * @param overrides - Optional partial upload data to override defaults
 * @returns Complete file upload data object
 */
export function generateFileUpload(
  file?: TestFile,
  overrides?: Partial<Omit<TestFileUpload, 'file'>>
): TestFileUpload {
  const random = Math.random().toString(36).substring(2, 6);

  const defaultUpload: TestFileUpload = {
    file: file ?? generateTextFile(),
    description: `Test upload ${random}`,
    isActive: true,
  };

  return {
    ...defaultUpload,
    ...overrides,
    file: file ?? defaultUpload.file,
  };
}

/**
 * Predefined test files for specific scenarios.
 * Use these for consistent test data when unique filenames aren't required.
 */
export const TEST_FILES = {
  /**
   * Standard small text file for basic upload tests
   */
  smallText: (): TestFile => generateTextFile({ size: FILE_SIZES.SMALL }),

  /**
   * Medium-sized text file
   */
  mediumText: (): TestFile => generateTextFile({ size: FILE_SIZES.MEDIUM }),

  /**
   * Large text file for size limit testing
   */
  largeText: (): TestFile => generateTextFile({ size: FILE_SIZES.LARGE }),

  /**
   * Standard PDF document
   */
  pdf: (): TestFile => generatePDFFile(),

  /**
   * PNG image file
   */
  pngImage: (): TestFile => generateImageFile('png'),

  /**
   * JPEG image file
   */
  jpegImage: (): TestFile => generateImageFile('jpeg'),

  /**
   * GIF image file
   */
  gifImage: (): TestFile => generateImageFile('gif'),

  /**
   * Word document (docx)
   */
  wordDoc: (): TestFile => generateWordFile('docx'),

  /**
   * Excel spreadsheet (xlsx)
   */
  excelSheet: (): TestFile => generateExcelFile('xlsx'),

  /**
   * PowerPoint presentation (pptx)
   */
  powerPoint: (): TestFile => generatePowerPointFile('pptx'),

  /**
   * CSV file for data import testing
   */
  csv: (): TestFile => ({
    name: generateFileName('csv'),
    mimeType: MIME_TYPES.CSV,
    extension: '.csv',
    size: FILE_SIZES.SMALL,
    content: 'id,name,value\n1,test,100\n2,test2,200',
    fileType: 'other',
  }),

  /**
   * JSON file
   */
  json: (): TestFile => ({
    name: generateFileName('json'),
    mimeType: MIME_TYPES.JSON,
    extension: '.json',
    size: FILE_SIZES.TINY,
    content: JSON.stringify({ test: true, data: [1, 2, 3] }),
    fileType: 'other',
  }),
} as const;

/**
 * Invalid file data for testing error handling and validation
 */
export const INVALID_FILES = {
  /**
   * File with empty name (for validation testing)
   */
  emptyName: (): Partial<TestFile> => ({
    name: '',
    mimeType: MIME_TYPES.TXT,
    extension: '.txt',
    content: 'Test content',
    fileType: 'text',
  }),

  /**
   * File with forbidden executable extension
   */
  executable: (): TestFile => ({
    name: generateFileName('exe'),
    mimeType: 'application/octet-stream',
    extension: '.exe',
    size: FILE_SIZES.SMALL,
    content: 'Fake executable content',
    fileType: 'other',
  }),

  /**
   * File with forbidden script extension (Python)
   */
  pythonScript: (): TestFile => ({
    name: generateFileName('py'),
    mimeType: 'text/x-python',
    extension: '.py',
    size: FILE_SIZES.TINY,
    content: 'print("test")',
    fileType: 'other',
  }),

  /**
   * File with forbidden script extension (JavaScript)
   */
  jsScript: (): TestFile => ({
    name: generateFileName('js'),
    mimeType: 'application/javascript',
    extension: '.js',
    size: FILE_SIZES.TINY,
    content: 'console.log("test");',
    fileType: 'other',
  }),

  /**
   * File with forbidden shell script extension
   */
  shellScript: (): TestFile => ({
    name: generateFileName('sh'),
    mimeType: 'application/x-sh',
    extension: '.sh',
    size: FILE_SIZES.TINY,
    content: '#!/bin/bash\necho "test"',
    fileType: 'other',
  }),

  /**
   * File with forbidden batch file extension
   */
  batchFile: (): TestFile => ({
    name: generateFileName('bat'),
    mimeType: 'application/x-bat',
    extension: '.bat',
    size: FILE_SIZES.TINY,
    content: '@echo off\necho test',
    fileType: 'other',
  }),

  /**
   * File with forbidden PowerShell extension
   */
  powershellScript: (): TestFile => ({
    name: generateFileName('ps1'),
    mimeType: 'application/x-powershell',
    extension: '.ps1',
    size: FILE_SIZES.TINY,
    content: 'Write-Host "test"',
    fileType: 'other',
  }),

  /**
   * File exceeding size limit (simulated)
   */
  oversized: (): TestFile => ({
    name: generateFileName('txt'),
    mimeType: MIME_TYPES.TXT,
    extension: '.txt',
    size: 100 * 1024 * 1024, // 100 MB
    content: 'Simulated oversized content',
    fileType: 'text',
  }),

  /**
   * File with empty content
   */
  emptyContent: (): TestFile => ({
    name: generateFileName('txt'),
    mimeType: MIME_TYPES.TXT,
    extension: '.txt',
    size: 0,
    content: '',
    fileType: 'text',
  }),

  /**
   * File with mismatched extension and MIME type
   */
  mismatchedType: (): TestFile => ({
    name: generateFileName('pdf'),
    mimeType: MIME_TYPES.TXT, // Mismatched - claims to be text but has .pdf extension
    extension: '.pdf',
    size: FILE_SIZES.SMALL,
    content: 'This is actually plain text, not a PDF',
    fileType: 'pdf',
  }),
} as const;

/**
 * File type categories for grouping tests
 */
export const FILE_TYPE_CATEGORIES = {
  documents: ['pdf', 'word', 'excel', 'powerpoint', 'text'] as FileType[],
  images: ['image'] as FileType[],
  all: ['pdf', 'word', 'excel', 'powerpoint', 'image', 'text', 'other'] as FileType[],
} as const;

/**
 * Gets file type from extension.
 * Mirrors backend logic for detect_file_type.
 *
 * @param extension - File extension (with or without leading dot)
 * @returns FileType enum value
 */
export function getFileTypeFromExtension(extension: string): FileType {
  const ext = extension.toLowerCase().startsWith('.') ? extension.toLowerCase() : `.${extension.toLowerCase()}`;

  const extensionMapping: Record<string, FileType> = {
    '.pdf': 'pdf',
    '.doc': 'word',
    '.docx': 'word',
    '.xls': 'excel',
    '.xlsx': 'excel',
    '.ppt': 'powerpoint',
    '.pptx': 'powerpoint',
    '.jpg': 'image',
    '.jpeg': 'image',
    '.png': 'image',
    '.gif': 'image',
    '.txt': 'text',
  };

  return extensionMapping[ext] ?? 'other';
}

/**
 * Checks if a file extension is forbidden.
 *
 * @param extension - File extension to check (with or without leading dot)
 * @returns True if the extension is forbidden
 */
export function isForbiddenExtension(extension: string): boolean {
  const ext = extension.toLowerCase().startsWith('.') ? extension.toLowerCase() : `.${extension.toLowerCase()}`;
  return FORBIDDEN_EXTENSIONS.includes(ext as typeof FORBIDDEN_EXTENSIONS[number]);
}
