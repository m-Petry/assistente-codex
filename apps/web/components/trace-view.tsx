"use client"

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface TraceStep {
  node: string;
  [key: string]: any; // Allow other properties
}

interface TraceViewProps {
  trace: TraceStep[];
}

export function TraceView({ trace }: TraceViewProps) {
  if (!trace || trace.length === 0) {
    return null;
  }

  return (
    <Card className="mt-2 bg-gray-100 dark:bg-gray-900 border-gray-200 dark:border-gray-700">
      <CardHeader className="p-4">
        <CardTitle className="text-sm font-semibold">Rastro de Execução do Agente</CardTitle>
      </CardHeader>
      <CardContent className="p-4 pt-0 text-xs">
        <ol className="relative border-l border-gray-200 dark:border-gray-700">
          {trace.map((step, index) => (
            <li key={index} className="mb-4 ml-4">
              <div className="absolute w-3 h-3 bg-gray-300 rounded-full mt-1.5 -left-1.5 border border-white dark:border-gray-900 dark:bg-gray-600"></div>
              <time className="mb-1 text-xs font-normal leading-none text-gray-500 dark:text-gray-400">
                Passo {index + 1}
              </time>
              <h3 className="font-semibold text-gray-900 dark:text-white">
                {step.node}
              </h3>
            </li>
          ))}
        </ol>
      </CardContent>
    </Card>
  );
}
