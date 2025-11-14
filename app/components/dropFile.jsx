// app/components/dropFile.jsx
'use client';
import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { ArrowUpFromLine } from 'lucide-react'

export default function DropFile({ onDrop }) {
    const onDropCallback = useCallback(acceptedFiles => {
        if (onDrop) {
            onDrop(acceptedFiles);
        }
    }, [onDrop]);
    
    const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
        onDrop: onDropCallback,
        accept: {
            '.humansign': []
        }
    })

    return (
        <div className="w-full h-[30vh]" {...getRootProps()}>
            <input {...getInputProps()} />
            {
                isDragActive ?
                    <div className="flex shadow-md rounded-lg flex-col items-center justify-center h-[30vh] border-2 border-dashed border-blue-400 bg-blue-50">
                        <ArrowUpFromLine className="text-blue-500 mb-2" />
                        <p className="text-blue-600 font-medium">Drop the .humansign file here</p>
                    </div> :
                    <div className="flex shadow-md rounded-lg flex-col items-center justify-center h-[30vh] border-2 border-dashed border-gray-300 hover:border-blue-400 transition-colors cursor-pointer">
                        <ArrowUpFromLine className="text-gray-400 mb-2" />
                        <p className="text-gray-600">Drag &amp; drop a .humansign file here, or click to select</p>
                        <p className="text-sm text-gray-400 mt-2">Supports .humansign files only</p>
                    </div>
            }
        </div>
    )
}