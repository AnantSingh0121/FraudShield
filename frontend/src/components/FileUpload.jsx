import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Upload, FileText } from "lucide-react";
import { toast } from "sonner";

const FileUpload = ({ onFileUpload }) => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const validTypes = ['text/csv', 'application/json'];
      if (!validTypes.includes(file.type) && !file.name.endsWith('.csv') && !file.name.endsWith('.json')) {
        toast.error('Please upload a CSV or JSON file');
        return;
      }
      setSelectedFile(file);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first');
      return;
    }

    setUploading(true);
    try {
      await onFileUpload(selectedFile);
      setSelectedFile(null);
      const fileInput = document.getElementById('file-upload');
      if (fileInput) fileInput.value = '';
    } catch (error) {
      console.error('Upload error:', error);
    } finally {
      setUploading(false);
    }
  };

  return (
    <Card className="glass-card hover-lift" data-testid="file-upload-card">
      <CardHeader>
        <CardTitle className="text-2xl flex items-center gap-2">
          <Upload className="w-6 h-6" />
          Data Ingestion
        </CardTitle>
        <CardDescription>
          Upload transaction data in CSV or JSON format for fraud analysis
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="flex items-center gap-4">
          <div className="flex-1">
            <label htmlFor="file-upload" className="cursor-pointer">
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 hover:border-purple-500 transition-colors">
                <div className="flex items-center justify-center gap-3">
                  <FileText className="w-8 h-8 text-gray-400" />
                  <div>
                    <p className="text-sm font-medium text-gray-700">
                      {selectedFile ? selectedFile.name : 'Click to select file'}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      Supports CSV and JSON formats
                    </p>
                  </div>
                </div>
              </div>
              <input
                id="file-upload"
                type="file"
                accept=".csv,.json"
                onChange={handleFileChange}
                className="hidden"
                data-testid="file-input"
              />
            </label>
          </div>
          <Button
            onClick={handleUpload}
            disabled={!selectedFile || uploading}
            className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white"
            data-testid="upload-btn"
          >
            {uploading ? 'Uploading...' : 'Upload & Process'}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default FileUpload;
