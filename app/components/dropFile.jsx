'use client';
import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { ArrowUpFromLine } from 'lucide-react'

export default function DropFile() {
    const onDrop = useCallback(acceptedFiles => {
        // Do something with the files
        console.log(acceptedFiles);
    }, [])
    const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop })

    return (
        <div className="w-full h-[30vh]" {...getRootProps()}>
            <input {...getInputProps()} />
            {
                isDragActive ?
                    <div>
                        <p>Drop the files here ...</p>
                    </div> :
                    <div className="flex shadow-md rounded-lg flex-col items-center justify-center h-[30vh]">
                        <ArrowUpFromLine />
                        <p>Drag &amp; drop some files here, or click to select files</p>
                    </div>
            }
        </div>
    )
}